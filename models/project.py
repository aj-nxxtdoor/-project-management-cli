"""
Project model for the Project Management CLI Tool.
Represents a project that belongs to a user and contains tasks.
"""
from datetime import datetime


class Project:
    """Represents a project owned by a user, containing multiple tasks."""

    def __init__(self, project_id: str, name: str, description: str = "",
                 owner_id: str = None):
        """
        Initialize a Project.

        Args:
            project_id (str): Unique identifier for the project.
            name (str): Name of the project.
            description (str): Optional description of the project.
            owner_id (str): User ID of the project owner.
        """
        self.project_id = project_id
        self.name = name
        self.description = description
        self.owner_id = owner_id
        self.task_ids = []  # Ordered list of task IDs in this project
        self.created_at = datetime.now().isoformat()
        self.status = "active"  # active | completed | archived

    def add_task(self, task_id: str):
        """
        Link a task ID to this project.

        Args:
            task_id (str): The task ID to associate.
        """
        if task_id not in self.task_ids:
            self.task_ids.append(task_id)

    def remove_task(self, task_id: str):
        """
        Unlink a task ID from this project.

        Args:
            task_id (str): The task ID to remove.
        """
        if task_id in self.task_ids:
            self.task_ids.remove(task_id)

    def update(self, name: str = None, description: str = None,
               status: str = None):
        """
        Update project fields. Only non-None values are changed.

        Args:
            name (str): New project name.
            description (str): New description.
            status (str): New status (active | completed | archived).
        """
        if name:
            self.name = name
        if description is not None:
            self.description = description
        if status in ("active", "completed", "archived"):
            self.status = status

    def to_dict(self) -> dict:
        """Serialize the Project to a dictionary for JSON storage."""
        return {
            "project_id": self.project_id,
            "name": self.name,
            "description": self.description,
            "owner_id": self.owner_id,
            "task_ids": self.task_ids,
            "created_at": self.created_at,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        """
        Deserialize a Project from a dictionary.

        Args:
            data (dict): Dictionary representation of a Project.

        Returns:
            Project: A reconstructed Project instance.
        """
        project = cls(
            data["project_id"],
            data["name"],
            data.get("description", ""),
            data.get("owner_id"),
        )
        project.task_ids = data.get("task_ids", [])
        project.created_at = data.get("created_at", datetime.now().isoformat())
        project.status = data.get("status", "active")
        return project

    def __repr__(self) -> str:
        return (f"Project(id={self.project_id}, name={self.name}, "
                f"status={self.status})")
