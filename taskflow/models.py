"""Core data models for taskflow."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional


class Priority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Status(Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    CANCELLED = "cancelled"


@dataclass
class Tag:
    """A label that can be attached to a task."""

    name: str
    color: str = "#0075ca"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Tag):
            return False
        return self.name == other.name

    def __hash__(self) -> int:
        return hash(self.name)

    def __repr__(self) -> str:
        return f"Tag(name={self.name!r})"


@dataclass
class Task:
    """Represents a single unit of trackable work."""

    id: int
    title: str
    description: str = ""
    status: Status = Status.TODO
    priority: Priority = Priority.MEDIUM
    tags: List[Tag] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    due_date: Optional[datetime] = None
    assignee: Optional[str] = None

    def is_overdue(self) -> bool:
        """Return True if the task is past its due date and not yet resolved."""
        if self.due_date is None:
            return False
        if self.status in (Status.DONE, Status.CANCELLED):
            return False
        return datetime.now() > self.due_date

    def add_tag(self, tag: Tag) -> None:
        """Add *tag* to this task; no-op if already present."""
        if tag not in self.tags:
            self.tags.append(tag)
            self.updated_at = datetime.now()

    def remove_tag(self, tag_name: str) -> bool:
        """Remove the tag with *tag_name*. Returns True if a tag was removed."""
        before = len(self.tags)
        self.tags = [t for t in self.tags if t.name != tag_name]
        removed = len(self.tags) < before
        if removed:
            self.updated_at = datetime.now()
        return removed

    def to_dict(self) -> Dict:
        """Serialise this task to a plain dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status.value,
            "priority": self.priority.value,
            "tags": [{"name": t.name, "color": t.color} for t in self.tags],
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "assignee": self.assignee,
        }
