"""
Task model for the Project Management CLI Tool.
Represents an individual unit of work within a project.
"""
from datetime import datetime


class Task:
    """Represents a task assigned to a project."""

    def __init__(self, task_id: str, title: str, description: str = "",
                 due_date: str = None):
        """
        Initialize a Task.

        Args:
            task_id (str): Unique identifier for the task.
            title (str): Short title of the task.
            description (str): Detailed description of the task.
            due_date (str): Optional ISO-format due date (YYYY-MM-DD).
        """
        self.task_id = task_id
        self.title = title
        self.description = description
        self.due_date = due_date
        self.completed = False
        self.contributor_ids = []  # User IDs assigned to this task
        self.created_at = datetime.now().isoformat()

    def mark_complete(self):
        """Mark this task as completed."""
        self.completed = True

    def mark_incomplete(self):
        """Mark this task as not yet completed."""
        self.completed = False

    def add_contributor(self, user_id: str):
        """
        Assign a user as a contributor to this task.

        Args:
            user_id (str): The user ID to add.
        """
        if user_id not in self.contributor_ids:
            self.contributor_ids.append(user_id)

    def remove_contributor(self, user_id: str):
        """
        Remove a contributor from this task.

        Args:
            user_id (str): The user ID to remove.
        """
        if user_id in self.contributor_ids:
            self.contributor_ids.remove(user_id)

    def to_dict(self) -> dict:
        """Serialize the Task to a dictionary for JSON storage."""
        return {
            "task_id": self.task_id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "completed": self.completed,
            "contributor_ids": self.contributor_ids,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """
        Deserialize a Task from a dictionary.

        Args:
            data (dict): Dictionary representation of a Task.

        Returns:
            Task: A reconstructed Task instance.
        """
        task = cls(
            data["task_id"],
            data["title"],
            data.get("description", ""),
            data.get("due_date"),
        )
        task.completed = data.get("completed", False)
        task.contributor_ids = data.get("contributor_ids", [])
        task.created_at = data.get("created_at", datetime.now().isoformat())
        return task

    def __repr__(self) -> str:
        status = "✓" if self.completed else "○"
        return f"Task({status} id={self.task_id}, title={self.title})"
