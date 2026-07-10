"""
storage.py
----------
Generic JSON storage layer used by every other module in the application.

This module is intentionally the ONLY place in the whole project that talks
directly to the filesystem. Every manager class (UserManager, CompanyManager,
ApplicationManager, etc.) reads and writes data through the functions defined
here. Keeping file handling isolated in one module means:

    * Business logic modules stay clean and focused on their own job.
    * If we ever change *how* data is stored (e.g. move from JSON files to a
      database), only this file needs to change.
"""

import json
import os

# The folder where all JSON data files live.
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# Names of every JSON file the application uses.
DATA_FILES = [
    "users.json",
    "companies.json",
    "applications.json",
    "interviews.json",
    "rounds.json",
    "questions.json",
    "reports.json",
]


def ensure_data_files_exist():
    """
    Make sure the data/ folder and every required JSON file exist.
    Called once when the application starts up.
    Each file is initialised with an empty list [] if it doesn't exist yet.
    """
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

    for file_name in DATA_FILES:
        file_path = os.path.join(DATA_DIR, file_name)
        if not os.path.exists(file_path):
            try:
                with open(file_path, "w", encoding="utf-8") as f:
                    json.dump([], f)
            except OSError as error:
                print(f"[Storage Error] Could not create {file_name}: {error}")


def _file_path(file_name):
    """Build the full path to a data file inside the data/ folder."""
    return os.path.join(DATA_DIR, file_name)


def load_data(file_name):
    """
    Load and return the list of records stored in the given JSON file.
    Returns an empty list if the file is missing, empty, or corrupted,
    so the rest of the application never crashes because of a bad file.
    """
    path = _file_path(file_name)
    try:
        if not os.path.exists(path):
            ensure_data_files_exist()
        with open(path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return []
            return json.loads(content)
    except (json.JSONDecodeError, OSError) as error:
        print(f"[Storage Error] Could not read {file_name}: {error}")
        return []


def save_data(file_name, data):
    """
    Save the given list of records to the given JSON file, overwriting
    whatever was there before. Returns True on success, False on failure.
    """
    path = _file_path(file_name)
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
        return True
    except OSError as error:
        print(f"[Storage Error] Could not write {file_name}: {error}")
        return False


def get_next_id(records):
    """
    Given a list of dictionaries that each contain an 'id' key, return the
    next integer id to use for a new record (max existing id + 1, or 1 if
    the list is empty). Centralising this avoids duplicate-id bugs.
    """
    if not records:
        return 1
    return max(record.get("id", 0) for record in records) + 1
