"""Tests for taskflow.tags."""

from pathlib import Path

import pytest

from taskflow.models import Tag
from taskflow.storage import TaskStorage
from taskflow.tags import TagManager


@pytest.fixture
def mgr(tmp_path: Path) -> TagManager:
    return TagManager(TaskStorage(db_path=tmp_path / "test.db"))


class TestTagManager:
    def test_assign_tag(self, mgr):
        task = mgr._storage.add("Tagged task")
        mgr.assign(task.id, "backend")
        tags = mgr.list_tags(task.id)
        assert any(t.name == "backend" for t in tags)

    def test_assign_normalises_case(self, mgr):
        task = mgr._storage.add("Task")
        mgr.assign(task.id, "BackEnd")
        tags = mgr.list_tags(task.id)
        assert any(t.name == "backend" for t in tags)

    def test_unassign_tag(self, mgr):
        task = mgr._storage.add("Task")
        mgr.assign(task.id, "frontend")
        mgr.unassign(task.id, "frontend")
        assert not mgr.list_tags(task.id)

    def test_find_by_tag(self, mgr):
        t1 = mgr._storage.add("Task 1")
        t2 = mgr._storage.add("Task 2")
        mgr.assign(t1.id, "urgent")
        mgr.assign(t2.id, "urgent")
        mgr._storage.add("Task 3")
        results = mgr.find_by_tag("urgent")
        assert len(results) == 2
