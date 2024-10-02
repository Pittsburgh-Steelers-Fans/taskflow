"""Unit tests for taskflow.models."""

from datetime import datetime, timedelta

import pytest

from taskflow.models import Priority, Status, Tag, Task


@pytest.fixture
def task():
    return Task(id=1, title="Fix login redirect", priority=Priority.HIGH)


@pytest.fixture
def tag():
    return Tag(name="backend", color="#e4e669")


class TestTag:
    def test_equality_same_name(self):
        assert Tag("bug") == Tag("bug")

    def test_equality_different_name(self):
        assert Tag("bug") != Tag("feature")

    def test_hashable(self):
        tags = {Tag("bug"), Tag("bug"), Tag("feature")}
        assert len(tags) == 2

    def test_repr(self):
        assert repr(Tag("bug")) == "Tag(name='bug')"


class TestTask:
    def test_defaults(self):
        t = Task(id=1, title="New task")
        assert t.status == Status.TODO
        assert t.priority == Priority.MEDIUM
        assert t.tags == []

    def test_not_overdue_no_due_date(self, task):
        assert not task.is_overdue()

    def test_not_overdue_future_date(self, task):
        task.due_date = datetime.now() + timedelta(days=7)
        assert not task.is_overdue()

    def test_overdue_past_date(self, task):
        task.due_date = datetime.now() - timedelta(days=1)
        assert task.is_overdue()

    def test_done_task_not_overdue(self, task):
        task.due_date = datetime.now() - timedelta(days=3)
        task.status = Status.DONE
        assert not task.is_overdue()

    def test_add_tag(self, task, tag):
        task.add_tag(tag)
        assert tag in task.tags

    def test_add_duplicate_tag_is_noop(self, task, tag):
        task.add_tag(tag)
        task.add_tag(tag)
        assert len(task.tags) == 1

    def test_remove_tag_returns_true(self, task, tag):
        task.add_tag(tag)
        assert task.remove_tag("backend") is True
        assert tag not in task.tags

    def test_remove_missing_tag_returns_false(self, task):
        assert task.remove_tag("nonexistent") is False

    def test_to_dict_structure(self, task):
        d = task.to_dict()
        assert d["id"] == 1
        assert d["title"] == "Fix login redirect"
        assert d["status"] == "todo"
        assert d["priority"] == "high"
        assert d["tags"] == []
        assert d["due_date"] is None
