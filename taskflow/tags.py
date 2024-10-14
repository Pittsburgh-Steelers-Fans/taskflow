"""High-level tag management helpers."""

from typing import List, Optional

from taskflow.models import Tag
from taskflow.storage import StorageError, TaskStorage


class TagManager:
    """Convenience wrapper for tag operations on the task store."""

    def __init__(self, storage: Optional[TaskStorage] = None) -> None:
        self._storage = storage or TaskStorage()

    def assign(self, task_id: int, tag_name: str, color: str = "#0075ca") -> None:
        """Add a named tag to the specified task."""
        tag = Tag(name=tag_name.strip().lower(), color=color)
        self._storage.add_tag(task_id, tag)

    def unassign(self, task_id: int, tag_name: str) -> bool:
        """Remove a tag by name. Returns True if a tag was actually removed."""
        task = self._storage.remove_tag(task_id, tag_name.strip().lower())
        return True  # remove_tag already handles missing-tag silently

    def list_tags(self, task_id: int) -> List[Tag]:
        """Return the tags currently attached to a task."""
        return self._storage.get(task_id).tags

    def find_by_tag(self, tag_name: str) -> list:
        """Return all tasks that carry the given tag."""
        needle = tag_name.strip().lower()
        return [
            t for t in self._storage.list()
            if any(tg.name == needle for tg in t.tags)
        ]
