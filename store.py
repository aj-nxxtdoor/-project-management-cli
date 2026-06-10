"""
store.py — In-memory data store with JSON persistence.
Acts as a repository layer between the CLI commands and raw file I/O.
"""
from models import User, Project, Task
from utils.storage import load_json, save_json

USERS_FILE = "users.json"
PROJECTS_FILE = "projects.json"
TASKS_FILE = "tasks.json"


class Store:
    """
    Central data store that loads from and persists to JSON files.
    All CLI command handlers interact with a shared Store instance.
    """

    def __init__(self):
        """Initialize the store and load all data from disk."""
        self._users = {}
        self._projects = {}
        self._tasks = {}
        self._load_all()

    # ── Private I/O ─────────────────────────────────────────────────────────

    def _load_all(self):
        """Load users, projects, and tasks from their JSON files."""
        raw_users = load_json(USERS_FILE)
        self._users = {uid: User.from_dict(d) for uid, d in raw_users.items()}

        raw_projects = load_json(PROJECTS_FILE)
        self._projects = {
            pid: Project.from_dict(d) for pid, d in raw_projects.items()
        }

        raw_tasks = load_json(TASKS_FILE)
        self._tasks = {
            tid: Task.from_dict(d) for tid, d in raw_tasks.items()
        }

    def _save_users(self):
        """Persist the users dictionary to disk."""
        save_json(USERS_FILE, {uid: u.to_dict() for uid, u in self._users.items()})

    def _save_projects(self):
        """Persist the projects dictionary to disk."""
        save_json(PROJECTS_FILE,
                  {pid: p.to_dict() for pid, p in self._projects.items()})

    def _save_tasks(self):
        """Persist the tasks dictionary to disk."""
        save_json(TASKS_FILE,
                  {tid: t.to_dict() for tid, t in self._tasks.items()})

    # ── User operations ──────────────────────────────────────────────────────

    def add_user(self, user: User):
        """
        Add a new user and persist.

        Args:
            user (User): The user to add.

        Raises:
            ValueError: If a user with that ID already exists.
        """
        if user.user_id in self._users:
            raise ValueError(f"User ID '{user.user_id}' already exists.")
        self._users[user.user_id] = user
        self._save_users()

    def get_user(self, user_id: str):
        """
        Retrieve a user by ID.

        Args:
            user_id (str): The user ID to look up.

        Returns:
            User | None: The user, or None if not found.
        """
        return self._users.get(user_id)

    def get_all_users(self) -> list[User]:
        """Return all users as a list."""
        return list(self._users.values())

    def find_users_by_name(self, query: str) -> list[User]:
        """
        Search users whose name contains the query (case-insensitive).

        Args:
            query (str): Partial name to search for.

        Returns:
            list[User]: Matching users.
        """
        q = query.lower()
        return [u for u in self._users.values() if q in u.name.lower()]

    def delete_user(self, user_id: str):
        """
        Delete a user and all their projects (and associated tasks).

        Args:
            user_id (str): The user ID to delete.

        Raises:
            KeyError: If the user does not exist.
        """
        user = self._users.pop(user_id, None)
        if not user:
            raise KeyError(f"User '{user_id}' not found.")
        for pid in list(user.project_ids):
            self._delete_project_internal(pid)
        self._save_users()
        self._save_projects()
        self._save_tasks()

    # ── Project operations ───────────────────────────────────────────────────

    def add_project(self, project: Project):
        """
        Add a new project, link it to its owner, and persist.

        Args:
            project (Project): The project to add.

        Raises:
            ValueError: If a project with that ID already exists.
            KeyError: If the owner user does not exist.
        """
        if project.project_id in self._projects:
            raise ValueError(f"Project ID '{project.project_id}' already exists.")
        owner = self.get_user(project.owner_id)
        if not owner:
            raise KeyError(f"Owner user '{project.owner_id}' not found.")
        self._projects[project.project_id] = project
        owner.add_project(project.project_id)
        self._save_projects()
        self._save_users()

    def get_project(self, project_id: str):
        """
        Retrieve a project by ID.

        Args:
            project_id (str): The project ID to look up.

        Returns:
            Project | None: The project, or None if not found.
        """
        return self._projects.get(project_id)

    def get_all_projects(self) -> list[Project]:
        """Return all projects as a list."""
        return list(self._projects.values())

    def get_user_projects(self, user_id: str) -> list[Project]:
        """
        Return all projects belonging to a specific user.

        Args:
            user_id (str): The user whose projects to retrieve.

        Returns:
            list[Project]: The user's projects.
        """
        user = self.get_user(user_id)
        if not user:
            return []
        return [self._projects[pid] for pid in user.project_ids
                if pid in self._projects]

    def search_projects(self, query: str) -> list[Project]:
        """
        Search projects by name or description (case-insensitive).

        Args:
            query (str): Search string.

        Returns:
            list[Project]: Matching projects.
        """
        q = query.lower()
        return [
            p for p in self._projects.values()
            if q in p.name.lower() or q in p.description.lower()
        ]

    def update_project(self, project_id: str, **kwargs):
        """
        Update mutable fields of a project and persist.

        Args:
            project_id (str): The project to update.
            **kwargs: Fields to update (name, description, status).

        Raises:
            KeyError: If the project does not exist.
        """
        project = self.get_project(project_id)
        if not project:
            raise KeyError(f"Project '{project_id}' not found.")
        project.update(**kwargs)
        self._save_projects()

    def delete_project(self, project_id: str):
        """
        Delete a project and all its tasks, and unlink from owner.

        Args:
            project_id (str): The project ID to delete.

        Raises:
            KeyError: If the project does not exist.
        """
        project = self._projects.get(project_id)
        if not project:
            raise KeyError(f"Project '{project_id}' not found.")
        owner = self.get_user(project.owner_id)
        if owner:
            owner.remove_project(project_id)
            self._save_users()
        self._delete_project_internal(project_id)
        self._save_projects()
        self._save_tasks()

    def _delete_project_internal(self, project_id: str):
        """
        Remove a project and its tasks from in-memory store (no save).

        Args:
            project_id (str): Project ID.
        """
        project = self._projects.pop(project_id, None)
        if project:
            for tid in project.task_ids:
                self._tasks.pop(tid, None)

    # ── Task operations ──────────────────────────────────────────────────────

    def add_task(self, task: Task, project_id: str):
        """
        Add a new task, link it to a project, and persist.

        Args:
            task (Task): The task to add.
            project_id (str): ID of the project to assign to.

        Raises:
            ValueError: If a task with that ID already exists.
            KeyError: If the project does not exist.
        """
        if task.task_id in self._tasks:
            raise ValueError(f"Task ID '{task.task_id}' already exists.")
        project = self.get_project(project_id)
        if not project:
            raise KeyError(f"Project '{project_id}' not found.")
        self._tasks[task.task_id] = task
        project.add_task(task.task_id)
        self._save_tasks()
        self._save_projects()

    def get_task(self, task_id: str):
        """
        Retrieve a task by ID.

        Args:
            task_id (str): The task ID to look up.

        Returns:
            Task | None: The task, or None if not found.
        """
        return self._tasks.get(task_id)

    def get_project_tasks(self, project_id: str) -> list[Task]:
        """
        Return all tasks belonging to a specific project.

        Args:
            project_id (str): The project whose tasks to retrieve.

        Returns:
            list[Task]: The project's tasks.
        """
        project = self.get_project(project_id)
        if not project:
            return []
        return [self._tasks[tid] for tid in project.task_ids
                if tid in self._tasks]

    def complete_task(self, task_id: str):
        """
        Mark a task as completed and persist.

        Args:
            task_id (str): The task ID to complete.

        Raises:
            KeyError: If the task does not exist.
        """
        task = self.get_task(task_id)
        if not task:
            raise KeyError(f"Task '{task_id}' not found.")
        task.mark_complete()
        self._save_tasks()

    def reopen_task(self, task_id: str):
        """
        Reopen a completed task and persist.

        Args:
            task_id (str): The task ID to reopen.

        Raises:
            KeyError: If the task does not exist.
        """
        task = self.get_task(task_id)
        if not task:
            raise KeyError(f"Task '{task_id}' not found.")
        task.mark_incomplete()
        self._save_tasks()

    def assign_contributor(self, task_id: str, user_id: str):
        """
        Assign a user as a contributor to a task.

        Args:
            task_id (str): The task ID.
            user_id (str): The user ID to assign.

        Raises:
            KeyError: If the task or user does not exist.
        """
        task = self.get_task(task_id)
        if not task:
            raise KeyError(f"Task '{task_id}' not found.")
        if not self.get_user(user_id):
            raise KeyError(f"User '{user_id}' not found.")
        task.add_contributor(user_id)
        self._save_tasks()

    def delete_task(self, task_id: str):
        """
        Delete a task and unlink it from its project.

        Args:
            task_id (str): The task ID to delete.

        Raises:
            KeyError: If the task does not exist.
        """
        task = self._tasks.pop(task_id, None)
        if not task:
            raise KeyError(f"Task '{task_id}' not found.")
        # Unlink from any project that references this task
        for project in self._projects.values():
            project.remove_task(task_id)
        self._save_tasks()
        self._save_projects()
