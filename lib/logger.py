import os
import atexit
from datetime import datetime

_log_file = None
_active = False


def init_session(mode: str = "menu") -> None:
    global _log_file, _active
    log_dir = os.path.join(os.path.expanduser("~"), ".pdfmagick")
    try:
        os.makedirs(log_dir, exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%dT%H-%M-%S")
        log_path = os.path.join(log_dir, f"pdfmagick-{timestamp}.log")
        _log_file = open(log_path, "w", encoding="utf-8")
        _active = True
        atexit.register(close)
        log("SESSION START", f"mode: {mode}")
    except Exception as e:
        print(f"Warning: Could not create log file: {e}")
        _active = False


def log(event_type: str, message: str = "") -> None:
    if not _active or _log_file is None:
        return
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {event_type}"
    if message:
        line += f": {message}"
    try:
        _log_file.write(line + "\n")
        _log_file.flush()
    except Exception:
        pass


def close() -> None:
    global _log_file, _active
    if not _active or _log_file is None:
        return
    try:
        log("SESSION END")
        _log_file.flush()
        _log_file.close()
    except Exception:
        pass
    finally:
        _active = False
        _log_file = None
