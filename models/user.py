"""
User model for the Project Management CLI Tool.
Represents a system user who can own projects.
"""


class User:
    """Represents a user in the project management system."""

    def __init__(self, user_id: str, name: str, email: str):
        """
        Initialize a User.

        Args:
            user_id (str): Unique identifier for the user.
            name (str): Full name of the user.
            email (str): Email address of the user.
        """
        self.user_id = user_id
        self.name = name
        self.email = email
        self.project_ids = []  # List of project IDs owned by this user

    def add_project(self, project_id: str):
        """
        Link a project ID to this user.

        Args:
            project_id (str): The project ID to associate.
        """
        if project_id not in self.project_ids:
            self.project_ids.append(project_id)

    def remove_project(self, project_id: str):
        """
        Unlink a project ID from this user.

        Args:
            project_id (str): The project ID to remove.
        """
        if project_id in self.project_ids:
            self.project_ids.remove(project_id)

    def to_dict(self) -> dict:
        """Serialize the User to a dictionary for JSON storage."""
        return {
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "project_ids": self.project_ids,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """
        Deserialize a User from a dictionary.

        Args:
            data (dict): Dictionary representation of a User.

        Returns:
            User: A reconstructed User instance.
        """
        user = cls(data["user_id"], data["name"], data["email"])
        user.project_ids = data.get("project_ids", [])
        return user

    def __repr__(self) -> str:
        return f"User(id={self.user_id}, name={self.name}, email={self.email})"
