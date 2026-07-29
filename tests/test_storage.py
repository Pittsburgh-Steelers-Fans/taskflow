"""Integration tests for taskflow.storage."""

import pytest
from pathlib import Path

from taskflow.models import Priority, Status, Tag
from taskflow.storage import StorageError, TaskStorage


@pytest.fixture
def store(tmp_path: Path) -> TaskStorage:
    return TaskStorage(db_path=tmp_path / "test.db")


class TestTaskStorage:
    def test_add_returns_task_with_id(self, store):
        t = store.add("Write unit tests")
        assert t.id is not None
        assert t.title == "Write unit tests"
        assert t.status == Status.TODO

    def test_add_empty_title_raises(self, store):
        with pytest.raises(StorageError, match="empty"):
            store.add("")

    def test_add_whitespace_title_raises(self, store):
        with pytest.raises(StorageError, match="empty"):
            store.add("   ")

    def test_add_with_priority(self, store):
        t = store.add("Critical bug", priority=Priority.CRITICAL)
        assert t.priority == Priority.CRITICAL

    def test_get_existing_task(self, store):
        created = store.add("Test task")
        fetched = store.get(created.id)
        assert fetched.id == created.id
        assert fetched.title == created.title

    def test_get_missing_task_raises(self, store):
        with pytest.raises(StorageError):
            store.get(99999)

    def test_list_returns_all(self, store):
        store.add("Task A")
        store.add("Task B")
        store.add("Task C")
        assert len(store.list()) == 3

    def test_list_filter_by_status(self, store):
        t = store.add("Done task")
        store.add("Open task")
        store.update(t.id, status=Status.DONE)
        assert len(store.list(status=Status.DONE)) == 1

    def test_list_filter_by_priority(self, store):
        store.add("Low priority task", priority=Priority.LOW)
        store.add("High priority task", priority=Priority.HIGH)
        assert len(store.list(priority=Priority.LOW)) == 1

    def test_update_status(self, store):
        t = store.add("Task")
        updated = store.update(t.id, status=Status.IN_PROGRESS)
        assert updated.status == Status.IN_PROGRESS

    def test_update_unknown_field_raises(self, store):
        t = store.add("Task")
        with pytest.raises(StorageError, match="Unknown field"):
            store.update(t.id, bad_field="value")

    def test_add_and_remove_tag(self, store):
        t = store.add("Tagged task")
        tag = Tag(name="backend")
        store.add_tag(t.id, tag)
        fetched = store.get(t.id)
        assert any(tg.name == "backend" for tg in fetched.tags)
        store.remove_tag(t.id, "backend")
        fetched = store.get(t.id)
        assert not any(tg.name == "backend" for tg in fetched.tags)

    def test_delete_task(self, store):
        t = store.add("To delete")
        store.delete(t.id)
        with pytest.raises(StorageError):
            store.get(t.id)

    def test_delete_missing_raises(self, store):
        with pytest.raises(StorageError):
            store.delete(99999)


class TestTitleSanitisation:
    """Regression tests for issue #2 – whitespace task titles."""

    def test_leading_trailing_whitespace_stripped(self, store):
        t = store.add("  Padded title  ")
        assert t.title == "Padded title"

    def test_internal_whitespace_collapsed(self, store):
        t = store.add("Has   extra   spaces")
        assert t.title == "Has extra spaces"

    def test_tab_normalised(self, store):
        t = store.add("Has\ttab")
        assert t.title == "Has tab"

    def test_newline_normalised(self, store):
        t = store.add("Line\none")
        assert t.title == "Line one"

    def test_whitespace_only_raises(self, store):
        with pytest.raises(StorageError):
            store.add("   \t\n  ")
