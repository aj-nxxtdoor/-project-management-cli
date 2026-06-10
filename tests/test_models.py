"""
tests/test_models.py — Unit tests for User, Project, and Task models.
Run with: pytest tests/
"""
import sys
import os

# Allow imports from parent directory
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.user import User
from models.project import Project
from models.task import Task


# ── User tests ────────────────────────────────────────────────────────────────

class TestUser:
    def test_create_user(self):
        """User is created with correct attributes."""
        user = User("u-001", "Alice", "alice@example.com")
        assert user.user_id == "u-001"
        assert user.name == "Alice"
        assert user.email == "alice@example.com"
        assert user.project_ids == []

    def test_add_project(self):
        """add_project links a project ID and prevents duplicates."""
        user = User("u-001", "Alice", "alice@example.com")
        user.add_project("p-001")
        user.add_project("p-001")  # duplicate
        assert user.project_ids == ["p-001"]

    def test_remove_project(self):
        """remove_project unlinks a project ID gracefully."""
        user = User("u-001", "Alice", "alice@example.com")
        user.add_project("p-001")
        user.remove_project("p-001")
        assert user.project_ids == []

    def test_serialization(self):
        """to_dict / from_dict round-trip preserves all fields."""
        user = User("u-001", "Alice", "alice@example.com")
        user.add_project("p-001")
        d = user.to_dict()
        restored = User.from_dict(d)
        assert restored.user_id == user.user_id
        assert restored.name == user.name
        assert restored.email == user.email
        assert restored.project_ids == user.project_ids


# ── Project tests ─────────────────────────────────────────────────────────────

class TestProject:
    def test_create_project(self):
        """Project is created with correct defaults."""
        p = Project("p-001", "Sprint 1", "First sprint", "u-001")
        assert p.project_id == "p-001"
        assert p.name == "Sprint 1"
        assert p.status == "active"
        assert p.task_ids == []

    def test_update_fields(self):
        """update() changes only the provided fields."""
        p = Project("p-001", "Sprint 1", owner_id="u-001")
        p.update(name="Sprint 2", status="completed")
        assert p.name == "Sprint 2"
        assert p.status == "completed"

    def test_invalid_status_ignored(self):
        """update() with invalid status does not change the status."""
        p = Project("p-001", "Sprint 1", owner_id="u-001")
        p.update(status="invalid_status")
        assert p.status == "active"

    def test_add_remove_task(self):
        """add_task and remove_task manage task_ids correctly."""
        p = Project("p-001", "Sprint 1", owner_id="u-001")
        p.add_task("t-001")
        p.add_task("t-001")  # duplicate
        assert p.task_ids == ["t-001"]
        p.remove_task("t-001")
        assert p.task_ids == []

    def test_serialization(self):
        """to_dict / from_dict round-trip preserves all fields."""
        p = Project("p-001", "Sprint 1", "A sprint", "u-001")
        p.add_task("t-001")
        p.status = "completed"
        d = p.to_dict()
        restored = Project.from_dict(d)
        assert restored.project_id == p.project_id
        assert restored.name == p.name
        assert restored.status == p.status
        assert restored.task_ids == p.task_ids


# ── Task tests ────────────────────────────────────────────────────────────────

class TestTask:
    def test_create_task(self):
        """Task is created with correct defaults."""
        t = Task("t-001", "Write tests", "Cover edge cases", "2026-07-01")
        assert t.task_id == "t-001"
        assert t.title == "Write tests"
        assert t.completed is False
        assert t.contributor_ids == []

    def test_mark_complete_and_reopen(self):
        """Tasks can be completed and reopened."""
        t = Task("t-001", "Write tests")
        t.mark_complete()
        assert t.completed is True
        t.mark_incomplete()
        assert t.completed is False

    def test_add_remove_contributor(self):
        """Contributors can be added and removed, no duplicates."""
        t = Task("t-001", "Write tests")
        t.add_contributor("u-001")
        t.add_contributor("u-001")  # duplicate
        assert t.contributor_ids == ["u-001"]
        t.remove_contributor("u-001")
        assert t.contributor_ids == []

    def test_serialization(self):
        """to_dict / from_dict round-trip preserves all fields."""
        t = Task("t-001", "Write tests", "Edge cases", "2026-07-01")
        t.mark_complete()
        t.add_contributor("u-001")
        d = t.to_dict()
        restored = Task.from_dict(d)
        assert restored.task_id == t.task_id
        assert restored.title == t.title
        assert restored.completed is True
        assert restored.contributor_ids == ["u-001"]
        assert restored.due_date == "2026-07-01"
