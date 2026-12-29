import os
import atexit
import logging
from datetime import datetime

_log_file = None
_active = False


class _LibraryLogFormatter(logging.Formatter):
    """Prefixes messages with the emitting library's top-level package name
    (e.g. '[pypdf] ...'), so warnings raised by dependencies during a PDF
    operation are clearly distinguishable from the tool's own output and the
    AI's responses."""

    def format(self, record):
        library = record.name.split('.')[0]
        return f"[{library}] {super().format(record)}"


def configure_library_logging(level=logging.WARNING):
    """Routes warnings/errors logged by third-party libraries (pypdf, PIL, etc.)
    to the console with a library-name prefix. Applies process-wide, so it covers
    every operation regardless of whether it's triggered from the menu, AI mode,
    a single file, or a batch run."""
    handler = logging.StreamHandler()
    handler.setFormatter(_LibraryLogFormatter("%(message)s"))
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(level)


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
