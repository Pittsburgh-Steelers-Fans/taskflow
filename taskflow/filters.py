"""Composable filter predicates for task queries."""

from datetime import datetime
from typing import Callable, List

from taskflow.models import Priority, Status, Task

FilterFn = Callable[[Task], bool]


def by_status(status: Status) -> FilterFn:
    return lambda t: t.status == status


def by_priority(priority: Priority) -> FilterFn:
    return lambda t: t.priority == priority


def by_assignee(assignee: str) -> FilterFn:
    return lambda t: t.assignee == assignee


def by_tag(tag_name: str) -> FilterFn:
    return lambda t: any(tg.name == tag_name for tg in t.tags)


def is_overdue() -> FilterFn:
    return lambda t: t.is_overdue()


def due_before(cutoff: datetime) -> FilterFn:
    return lambda t: t.due_date is not None and t.due_date < cutoff


def apply(tasks: List[Task], *filters: FilterFn) -> List[Task]:
    """Return tasks satisfying every filter in *filters*."""
    result = list(tasks)
    for f in filters:
        result = [t for t in result if f(t)]
    return result
