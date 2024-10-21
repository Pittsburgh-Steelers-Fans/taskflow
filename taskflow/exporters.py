"""Export tasks to external formats."""

import csv
import io
import json
from pathlib import Path
from typing import IO, List, Optional, Union

from taskflow.models import Task

CSV_FIELDS = [
    "id", "title", "description", "status", "priority",
    "tags", "assignee", "due_date", "created_at", "updated_at",
]


def _write_csv(tasks: List[Task], output: IO[str]) -> None:
    writer = csv.DictWriter(output, fieldnames=CSV_FIELDS, extrasaction="ignore")
    writer.writeheader()
    for task in tasks:
        row = task.to_dict()
        row["tags"] = ",".join(t["name"] for t in row["tags"])
        writer.writerow(row)


def export_csv(
    tasks: List[Task],
    destination: Union[str, Path, IO[str], None] = None,
) -> Optional[str]:
    """Serialise *tasks* to CSV.

    Returns a string if *destination* is None, otherwise writes to the
    given path or file-like object and returns None.
    """
    if destination is None:
        buf = io.StringIO()
        _write_csv(tasks, buf)
        return buf.getvalue()
    if isinstance(destination, (str, Path)):
        with open(destination, "w", newline="", encoding="utf-8") as fh:
            _write_csv(tasks, fh)
    else:
        _write_csv(tasks, destination)
    return None


def export_json(
    tasks: List[Task],
    destination: Union[str, Path, IO[str], None] = None,
    indent: int = 2,
) -> Optional[str]:
    """Serialise *tasks* to JSON.

    Returns a string if *destination* is None, otherwise writes to the
    given path or file-like object and returns None.
    """
    text = json.dumps([t.to_dict() for t in tasks], indent=indent, default=str)
    if destination is None:
        return text
    if isinstance(destination, (str, Path)):
        Path(destination).write_text(text, encoding="utf-8")
    else:
        destination.write(text)
    return None
