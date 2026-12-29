import json
import os
import sys

STATE_FILENAME = "pdfmagick_state.json"


def get_app_dir() -> str:
    """Returns the directory where the CLI executable or main.py lives."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def get_state_path() -> str:
    """Returns the full path to the shared runtime state/config JSON file."""
    return os.path.join(get_app_dir(), STATE_FILENAME)


def load_state(path: str | None = None) -> dict:
    """Loads the runtime state dictionary from disk, returning {} on failure."""
    state_path = path or get_state_path()
    try:
        with open(state_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def update_state(key: str, value, path: str | None = None) -> bool:
    """Updates a single top-level key in the runtime state file, preserving others.

    Returns True on success, False if the file cannot be written (e.g., read-only dir).
    """
    state_path = path or get_state_path()
    data = load_state(state_path)
    data[key] = value
    tmp_path = f"{state_path}.tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        os.replace(tmp_path, state_path)
        return True
    except OSError:
        try:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
        except OSError:
            pass
        return False
