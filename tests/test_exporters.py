"""Tests for taskflow.exporters."""

import csv
import io
import json
from datetime import datetime

import pytest

from taskflow.exporters import export_csv, export_json
from taskflow.models import Priority, Status, Tag, Task


@pytest.fixture
def tasks():
    t1 = Task(id=1, title="Alpha task", priority=Priority.HIGH, status=Status.TODO)
    t1.add_tag(Tag("backend"))
    t2 = Task(
        id=2, title="Beta task", priority=Priority.LOW,
        status=Status.DONE, assignee="alice",
        due_date=datetime(2024, 12, 31),
    )
    return [t1, t2]


class TestExportCsv:
    def test_returns_string(self, tasks):
        assert isinstance(export_csv(tasks), str)

    def test_csv_header(self, tasks):
        reader = csv.DictReader(io.StringIO(export_csv(tasks)))
        assert "id" in reader.fieldnames and "title" in reader.fieldnames

    def test_row_count(self, tasks):
        rows = list(csv.DictReader(io.StringIO(export_csv(tasks))))
        assert len(rows) == 2

    def test_tags_flattened(self, tasks):
        rows = list(csv.DictReader(io.StringIO(export_csv(tasks))))
        assert rows[0]["tags"] == "backend"

    def test_write_to_path(self, tasks, tmp_path):
        out = tmp_path / "tasks.csv"
        assert export_csv(tasks, out) is None
        assert out.exists()


class TestExportJson:
    def test_returns_string(self, tasks):
        assert isinstance(export_json(tasks), str)

    def test_json_is_array(self, tasks):
        data = json.loads(export_json(tasks))
        assert isinstance(data, list) and len(data) == 2

    def test_json_keys(self, tasks):
        data = json.loads(export_json(tasks))
        assert {"id", "title", "tags", "status"}.issubset(data[0])

    def test_write_to_path(self, tasks, tmp_path):
        out = tmp_path / "tasks.json"
        export_json(tasks, out)
        assert json.loads(out.read_text())
