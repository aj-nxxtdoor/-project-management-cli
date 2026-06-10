"""
tests/test_store.py — Integration tests for the Store data layer.
Uses a temporary directory to isolate JSON files from real data.
Run with: pytest tests/
"""
import sys
import os
import json
import tempfile
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models import User, Project, Task
import utils.storage as storage_module


@pytest.fixture(autouse=True)
def tmp_data_dir(tmp_path, monkeypatch):
    """
    Redirect all storage I/O to a temporary directory for each test,
    ensuring tests are fully isolated from production data files.
    """
    monkeypatch.setattr(storage_module, "DATA_DIR", tmp_path)
    # Re-import store after patching so it picks up the temp directory
    if "store" in sys.modules:
        del sys.modules["store"]
    yield tmp_path


def make_store():
    """Import and instantiate a fresh Store, re-loading from the (empty) tmp dir."""
    if "store" in sys.modules:
        del sys.modules["store"]
    from store import Store
    return Store()


# ── User operations ───────────────────────────────────────────────────────────

class TestStoreUsers:
    def test_add_and_get_user(self):
        store = make_store()
        user = User("u-001", "Alice", "alice@example.com")
        store.add_user(user)
        assert store.get_user("u-001").name == "Alice"

    def test_duplicate_user_id_raises(self):
        store = make_store()
        store.add_user(User("u-001", "Alice", "alice@example.com"))
        with pytest.raises(ValueError):
            store.add_user(User("u-001", "Bob", "bob@example.com"))

    def test_get_all_users(self):
        store = make_store()
        store.add_user(User("u-001", "Alice", "alice@example.com"))
        store.add_user(User("u-002", "Bob", "bob@example.com"))
        assert len(store.get_all_users()) == 2

    def test_find_users_by_name(self):
        store = make_store()
        store.add_user(User("u-001", "Alice Smith", "a@example.com"))
        store.add_user(User("u-002", "Bob Jones", "b@example.com"))
        results = store.find_users_by_name("alice")
        assert len(results) == 1
        assert results[0].name == "Alice Smith"

    def test_delete_user_removes_projects(self):
        store = make_store()
        store.add_user(User("u-001", "Alice", "alice@example.com"))
        p = Project("p-001", "Sprint 1", owner_id="u-001")
        store.add_project(p)
        store.delete_user("u-001")
        assert store.get_user("u-001") is None
        assert store.get_project("p-001") is None


# ── Project operations ────────────────────────────────────────────────────────

class TestStoreProjects:
    def test_add_project_links_to_owner(self):
        store = make_store()
        store.add_user(User("u-001", "Alice", "alice@example.com"))
        store.add_project(Project("p-001", "Sprint 1", owner_id="u-001"))
        user = store.get_user("u-001")
        assert "p-001" in user.project_ids

    def test_add_project_unknown_owner_raises(self):
        store = make_store()
        with pytest.raises(KeyError):
            store.add_project(Project("p-001", "Sprint 1", owner_id="u-999"))

    def test_get_user_projects(self):
        store = make_store()
        store.add_user(User("u-001", "Alice", "alice@example.com"))
        store.add_project(Project("p-001", "Sprint 1", owner_id="u-001"))
        store.add_project(Project("p-002", "Sprint 2", owner_id="u-001"))
        projects = store.get_user_projects("u-001")
        assert len(projects) == 2

    def test_search_projects(self):
        store = make_store()
        store.add_user(User("u-001", "Alice", "alice@example.com"))
        store.add_project(Project("p-001", "Alpha Sprint", "first sprint", "u-001"))
        store.add_project(Project("p-002", "Beta Sprint", "second sprint", "u-001"))
        results = store.search_projects("alpha")
        assert len(results) == 1
        assert results[0].name == "Alpha Sprint"

    def test_update_project(self):
        store = make_store()
        store.add_user(User("u-001", "Alice", "alice@example.com"))
        store.add_project(Project("p-001", "Sprint 1", owner_id="u-001"))
        store.update_project("p-001", name="Sprint One", status="completed")
        p = store.get_project("p-001")
        assert p.name == "Sprint One"
        assert p.status == "completed"

    def test_delete_project_removes_tasks(self):
        store = make_store()
        store.add_user(User("u-001", "Alice", "alice@example.com"))
        store.add_project(Project("p-001", "Sprint 1", owner_id="u-001"))
        store.add_task(Task("t-001", "Write tests"), "p-001")
        store.delete_project("p-001")
        assert store.get_project("p-001") is None
        assert store.get_task("t-001") is None


# ── Task operations ───────────────────────────────────────────────────────────

class TestStoreTasks:
    def setup_method(self):
        """Create a fresh store with one user and one project before each test."""
        self.store = make_store()
        self.store.add_user(User("u-001", "Alice", "alice@example.com"))
        self.store.add_project(Project("p-001", "Sprint 1", owner_id="u-001"))

    def test_add_task_links_to_project(self):
        self.store.add_task(Task("t-001", "Write tests"), "p-001")
        project = self.store.get_project("p-001")
        assert "t-001" in project.task_ids

    def test_complete_and_reopen_task(self):
        self.store.add_task(Task("t-001", "Write tests"), "p-001")
        self.store.complete_task("t-001")
        assert self.store.get_task("t-001").completed is True
        self.store.reopen_task("t-001")
        assert self.store.get_task("t-001").completed is False

    def test_assign_contributor(self):
        self.store.add_task(Task("t-001", "Write tests"), "p-001")
        self.store.assign_contributor("t-001", "u-001")
        task = self.store.get_task("t-001")
        assert "u-001" in task.contributor_ids

    def test_assign_unknown_user_raises(self):
        self.store.add_task(Task("t-001", "Write tests"), "p-001")
        with pytest.raises(KeyError):
            self.store.assign_contributor("t-001", "u-999")

    def test_delete_task_unlinks_from_project(self):
        self.store.add_task(Task("t-001", "Write tests"), "p-001")
        self.store.delete_task("t-001")
        assert self.store.get_task("t-001") is None
        project = self.store.get_project("p-001")
        assert "t-001" not in project.task_ids


# ── Persistence ───────────────────────────────────────────────────────────────

class TestPersistence:
    def test_data_survives_reload(self, tmp_path):
        """
        Data saved by one Store instance should be readable by a new instance
        (simulating a program restart).
        """
        store1 = make_store()
        store1.add_user(User("u-001", "Alice", "alice@example.com"))
        store1.add_project(Project("p-001", "Sprint 1", owner_id="u-001"))
        store1.add_task(Task("t-001", "Write tests"), "p-001")
        store1.complete_task("t-001")

        # Reload from disk
        store2 = make_store()
        assert store2.get_user("u-001").name == "Alice"
        assert store2.get_project("p-001").name == "Sprint 1"
        task = store2.get_task("t-001")
        assert task is not None
        assert task.completed is True
