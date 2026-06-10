"""
helpers.py — Utility functions for ID generation and input validation.
"""
import re
import uuid
from datetime import datetime


def generate_id(prefix: str = "") -> str:
    """
    Generate a short unique ID, optionally prefixed.

    Args:
        prefix (str): A short string prepended to the ID (e.g. 'u', 'p', 't').

    Returns:
        str: e.g. 'u-3f2a1b'
    """
    short = uuid.uuid4().hex[:6]
    return f"{prefix}-{short}" if prefix else short


def validate_email(email: str) -> bool:
    """
    Check whether a string looks like a valid email address.

    Args:
        email (str): The string to validate.

    Returns:
        bool: True if the email format is valid.
    """
    pattern = r"^[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def validate_date(date_str: str) -> bool:
    """
    Check whether a string is a valid ISO date (YYYY-MM-DD).

    Args:
        date_str (str): The string to validate.

    Returns:
        bool: True if the date is valid.
    """
    if not date_str:
        return True  # Optional field — blank is fine
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def format_date(date_str: str) -> str:
    """
    Convert an ISO date string to a human-readable format.

    Args:
        date_str (str): ISO date string (YYYY-MM-DD).

    Returns:
        str: Formatted date like 'Jun 10, 2026', or the original string
             if parsing fails.
    """
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%b %d, %Y")
    except (ValueError, TypeError):
        return date_str or "—"


def truncate(text: str, max_len: int = 50) -> str:
    """
    Truncate a string with an ellipsis if it exceeds max_len.

    Args:
        text (str): Text to truncate.
        max_len (int): Maximum allowed length.

    Returns:
        str: Possibly truncated string.
    """
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."
