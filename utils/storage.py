"""
storage.py — File I/O utilities for persisting and loading data.
Uses JSON files stored in the data/ directory.
"""
import json
import os
from pathlib import Path

# Resolve the data directory relative to this file's location
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def _ensure_data_dir():
    """Create the data directory if it does not exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def _file_path(filename: str) -> Path:
    """
    Build the full path for a data file.

    Args:
        filename (str): e.g. 'users.json'

    Returns:
        Path: Full path to the file.
    """
    return DATA_DIR / filename


def load_json(filename: str):
    """
    Load JSON data from a file. Returns an empty dict if the file
    does not exist or is malformed.

    Args:
        filename (str): Name of the JSON file.

    Returns:
        dict | list: Parsed JSON content.
    """
    _ensure_data_dir()
    path = _file_path(filename)
    if not path.exists():
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def save_json(filename: str, data) -> None:
    """
    Persist data to a JSON file, creating it if needed.

    Args:
        filename (str): Name of the JSON file.
        data (dict | list): Data to serialize.
    """
    _ensure_data_dir()
    path = _file_path(filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def file_exists(filename: str) -> bool:
    """
    Check whether a data file exists.

    Args:
        filename (str): Name of the JSON file.

    Returns:
        bool: True if the file exists.
    """
    return _file_path(filename).exists()
