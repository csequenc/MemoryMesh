"""Exercise deterministic policy without a database, API key or embeddings."""

import unittest
from itertools import product

from app.models.memory import MemoryStatus as Status
from app.resolution.resolver import resolve_comparisons
from app.resolution.schemas import ComparisonResult, MemoryComparison, MemoryRelationship as Rel


def comparison(key, relation):
    return MemoryComparison(memory_id=key, relationship=relation, reason="fixture")


def plan(*items):
    return resolve_comparisons(ComparisonResult(comparisons=list(items)))


class ResolutionTests(unittest.TestCase):
    def test_new_fact(self):
        result = plan()
        self.assertTrue(result.should_insert)
        self.assertEqual(result.candidate_status, Status.ACTIVE)
        self.assertFalse(result.updates)

    def test_all_ordered_pairs(self):
        changes = {Rel.SUPERSEDE: Status.SUPERSEDED, Rel.CONFLICT: Status.UNRESOLVED}
        for pair in product(Rel, repeat=2):
            with self.subTest(pair=pair):
                items = [comparison(str(i), rel) for i, rel in enumerate(pair)]
                result = plan(*items)
                if Rel.DUPLICATE in pair:
                    self.assertFalse(result.should_insert)
                    self.assertIsNone(result.candidate_status)
                    self.assertFalse(result.updates)
                    continue
                self.assertTrue(result.should_insert)
                expected = Status.UNRESOLVED if Rel.CONFLICT in pair else Status.ACTIVE
                self.assertEqual(result.candidate_status, expected)
                self.assertEqual([(u.memory_id, u.status) for u in result.updates],
                                 [(str(i), changes[r]) for i, r in enumerate(pair) if r in changes])

    def test_ambiguous_targets_fail_before_duplicate_shortcut(self):
        with self.assertRaises(ValueError):
            plan(comparison("a", Rel.DUPLICATE), comparison("a", Rel.CONFLICT))
        with self.assertRaises(ValueError):
            plan(comparison(" ", Rel.SUPERSEDE))
