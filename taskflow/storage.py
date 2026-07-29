"""SQLite-backed storage for taskflow tasks."""

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Generator, List, Optional

from taskflow.models import Priority, Status, Tag, Task

DEFAULT_DB_PATH = Path.home() / ".taskflow" / "tasks.db"


class StorageError(Exception):
    """Raised when a storage operation cannot be completed."""



def _sanitise_title(title: str) -> str:
    """Strip whitespace and collapse internal runs to a single space.

    Raises StorageError for titles empty after sanitisation.
    Handles tabs, newlines, and Unicode whitespace via re.sub.
    """
    import re
    cleaned = re.sub(r"\s+", " ", title).strip()
    if not cleaned:
        raise StorageError("Task title cannot be empty.")
    return cleaned


class TaskStorage:
    """Persistent task store backed by a local SQLite database."""

    def __init__(self, db_path: Path = DEFAULT_DB_PATH) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextmanager
    def _connect(self) -> Generator[sqlite3.Connection, None, None]:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    title       TEXT    NOT NULL,
                    description TEXT    NOT NULL DEFAULT '',
                    status      TEXT    NOT NULL DEFAULT 'todo',
                    priority    TEXT    NOT NULL DEFAULT 'medium',
                    tags        TEXT    NOT NULL DEFAULT '[]',
                    created_at  TEXT    NOT NULL,
                    updated_at  TEXT    NOT NULL,
                    due_date    TEXT,
                    assignee    TEXT
                );

                CREATE INDEX IF NOT EXISTS idx_tasks_status       ON tasks(status);
                CREATE INDEX IF NOT EXISTS idx_tasks_priority     ON tasks(priority);
                CREATE INDEX IF NOT EXISTS idx_tasks_assignee     ON tasks(assignee);
                -- compound index covers common status+priority combination
                CREATE INDEX IF NOT EXISTS idx_tasks_status_prio  ON tasks(status, priority);
                -- covering index for ORDER BY created_at DESC
                CREATE INDEX IF NOT EXISTS idx_tasks_created_desc ON tasks(created_at DESC);
                """
            )

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def add(
        self,
        title: str,
        description: str = "",
        priority: Priority = Priority.MEDIUM,
        assignee: Optional[str] = None,
        due_date: Optional[datetime] = None,
    ) -> Task:
        """Persist a new task and return it with its assigned ID."""
        title = _sanitise_title(title)
        now = datetime.now().isoformat()
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO tasks (title, description, status, priority, tags,"
                " created_at, updated_at, due_date, assignee)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    title.strip(),
                    description,
                    Status.TODO.value,
                    priority.value,
                    "[]",
                    now,
                    now,
                    due_date.isoformat() if due_date else None,
                    assignee,
                ),
            )
            return self.get(cur.lastrowid)

    def get(self, task_id: int) -> Task:
        """Retrieve a task by ID; raises StorageError if not found."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM tasks WHERE id = ?", (task_id,)
            ).fetchone()
        if row is None:
            raise StorageError(f"No task found with id={task_id}.")
        return self._deserialise(row)

    def list(
        self,
        status: Optional[Status] = None,
        priority: Optional[Priority] = None,
        assignee: Optional[str] = None,
    ) -> List[Task]:
        """Return tasks matching the given filters, newest first."""
        query = "SELECT * FROM tasks WHERE 1=1"
        params: list = []
        if status:
            query += " AND status = ?"
            params.append(status.value)
        if priority:
            query += " AND priority = ?"
            params.append(priority.value)
        if assignee:
            query += " AND assignee = ?"
            params.append(assignee)
        query += " ORDER BY created_at DESC"
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [self._deserialise(r) for r in rows]

    def update(self, task_id: int, **kwargs) -> Task:
        """Apply keyword updates to a task and return the updated object."""
        allowed = {"title", "description", "status", "priority", "assignee", "due_date"}
        unknown = set(kwargs) - allowed
        if unknown:
            raise StorageError(f"Unknown field(s) for update: {', '.join(unknown)}")
        task = self.get(task_id)
        for key, val in kwargs.items():
            if key == "status" and isinstance(val, str):
                val = Status(val)
            if key == "priority" and isinstance(val, str):
                val = Priority(val)
            setattr(task, key, val)
        task.updated_at = datetime.now()
        with self._connect() as conn:
            conn.execute(
                "UPDATE tasks SET title=?, description=?, status=?, priority=?,"
                " updated_at=?, due_date=?, assignee=? WHERE id=?",
                (
                    task.title,
                    task.description,
                    task.status.value,
                    task.priority.value,
                    task.updated_at.isoformat(),
                    task.due_date.isoformat() if task.due_date else None,
                    task.assignee,
                    task_id,
                ),
            )
        return task

    def add_tag(self, task_id: int, tag: Tag) -> Task:
        """Attach *tag* to task *task_id*."""
        task = self.get(task_id)
        task.add_tag(tag)
        self._save_tags(task_id, task.tags)
        return task

    def remove_tag(self, task_id: int, tag_name: str) -> Task:
        """Remove the tag named *tag_name* from task *task_id*."""
        task = self.get(task_id)
        task.remove_tag(tag_name)
        self._save_tags(task_id, task.tags)
        return task

    def delete(self, task_id: int) -> None:
        """Permanently delete a task."""
        self.get(task_id)  # raises if missing
        with self._connect() as conn:
            conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _save_tags(self, task_id: int, tags: List[Tag]) -> None:
        data = json.dumps([{"name": t.name, "color": t.color} for t in tags])
        with self._connect() as conn:
            conn.execute(
                "UPDATE tasks SET tags=?, updated_at=? WHERE id=?",
                (data, datetime.now().isoformat(), task_id),
            )

    @staticmethod
    def _deserialise(row: sqlite3.Row) -> Task:
        tags = [
            Tag(name=t["name"], color=t.get("color", "#0075ca"))
            for t in json.loads(row["tags"])
        ]
        return Task(
            id=row["id"],
            title=row["title"],
            description=row["description"],
            status=Status(row["status"]),
            priority=Priority(row["priority"]),
            tags=tags,
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
            due_date=datetime.fromisoformat(row["due_date"]) if row["due_date"] else None,
            assignee=row["assignee"],
        )
