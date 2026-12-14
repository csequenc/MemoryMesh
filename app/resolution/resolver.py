from app.models.memory import MemoryStatus
from app.resolution.schemas import (
    ComparisonResult,
    MemoryRelationship,
    MemoryStatusUpdate,
    ResolutionPlan
)


def resolve_comparisons(
    result: ComparisonResult
) -> ResolutionPlan:

    """Plan one atomic transition per existing memory, without writing to storage."""
    seen = set()
    relationships = set()
    for comparison in result.comparisons:
        if not comparison.memory_id.strip() or comparison.memory_id in seen:
            raise ValueError("Resolution requires distinct nonempty memory IDs")
        seen.add(comparison.memory_id)
        relationships.add(comparison.relationship)

    if MemoryRelationship.DUPLICATE in relationships:
        return ResolutionPlan(should_insert=False)

    updates = []

    for comparison in result.comparisons:

        if comparison.relationship == MemoryRelationship.SUPERSEDE:
            updates.append(
                MemoryStatusUpdate(
                    memory_id=comparison.memory_id,
                    status=MemoryStatus.SUPERSEDED
                )
            )

        elif comparison.relationship == MemoryRelationship.CONFLICT:
            updates.append(
                MemoryStatusUpdate(
                    memory_id=comparison.memory_id,
                    status=MemoryStatus.UNRESOLVED
                )
            )

    candidate_status = (
        MemoryStatus.UNRESOLVED
        if MemoryRelationship.CONFLICT in relationships
        else MemoryStatus.ACTIVE
    )

    return ResolutionPlan(
        should_insert=True,
        candidate_status=candidate_status,
        updates=updates
    )
