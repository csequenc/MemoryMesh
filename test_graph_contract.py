import unittest

from app.graph.graph_builder import build_graph_data
from app.models.memory import Memory, MemoryStatus


class GraphContract(unittest.TestCase):
    def test_empty_graph(self):
        self.assertEqual(build_graph_data([]), {"nodes": [], "edges": []})

    def test_normalized_nodes_keep_distinct_evidence(self):
        facts = [
            Memory(subject="  Ada   Lee ", predicate="lives in", object_value="Delhi",
                   source_id="old", confidence=0.9, status=MemoryStatus.SUPERSEDED),
            Memory(subject="ADA LEE", predicate="lives in", object_value="Pune",
                   source_id="new", confidence=1),
        ]
        graph = build_graph_data(facts)
        labels = [node["data"]["label"] for node in graph["nodes"]]
        self.assertEqual(labels, ["Ada Lee", "Delhi", "Pune"])
        edges = [edge["data"] for edge in graph["edges"]]
        self.assertEqual([e["source"] for e in edges], ["entity:ada lee"] * 2)
        self.assertEqual([e["status"] for e in edges], ["SUPERSEDED", "ACTIVE"])
        self.assertEqual([e["source_id"] for e in edges], ["old", "new"])
        self.assertEqual([e["memory_id"] for e in edges], [m.memory_id for m in facts])
