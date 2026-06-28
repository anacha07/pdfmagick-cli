# Logging Feature Design

**Date:** 2026-06-28  
**Status:** Approved

## Overview

Add a per-session plain-text log file to pdfmagick-cli. Every time the CLI runs, a new log file is created capturing a timeline of the session: user inputs, operations performed (with target file), successes, errors, and cancellations.

## Log Storage

- Directory: `~/.pdfmagick/`
- Created automatically if it does not exist.
- One file per session, named: `pdfmagick-YYYY-MM-DDTHH-MM-SS.log`
- Example: `~/.pdfmagick/pdfmagick-2026-06-28T14-32-01.log`

## Log Format

Plain text. One event per line, always prefixed with an ISO-style timestamp:

```
[2026-06-28 14:32:01] SESSION START (mode: AI)
[2026-06-28 14:32:05] INPUT: "split my report.pdf into pages"
[2026-06-28 14:32:06] OPERATION: split_pdf → report.pdf
[2026-06-28 14:32:07] SUCCESS: Split into 5 pages → ~/Downloads/
[2026-06-28 14:32:08] AI_RESPONSE: Done! I've split report.pdf into 5 individual pages saved to ~/Downloads/.
[2026-06-28 14:32:10] INPUT: "encrypt missing.pdf"
[2026-06-28 14:32:11] OPERATION: add_password → missing.pdf
[2026-06-28 14:32:11] FAILURE: File 'missing.pdf' was not found
[2026-06-28 14:32:12] AI_RESPONSE: I couldn't find the file 'missing.pdf'. Please check the path and try again.
[2026-06-28 14:32:14] CANCELLED: operation cancelled by user
[2026-06-28 14:32:15] ERROR: An unexpected exception occurred: <traceback>
[2026-06-28 14:32:20] SESSION END
```

Event types:

| Type | Description |
|---|---|
| `SESSION START` | CLI launched; includes mode (AI or menu) |
| `INPUT` | Raw text/number the user entered |
| `OPERATION` | Operation name and target file, logged inside each lib function |
| `SUCCESS` | Operation completed successfully (menu mode) |
| `FAILURE` | Operation returned an error string (e.g. file not found, bad input); logged inside the lib file |
| `AI_RESPONSE` | Full text response from the AI agent (AI mode only) |
| `ERROR` | Unexpected Python exception caught in `main.py` |
| `CANCELLED` | User pressed Ctrl+C mid-operation |
| `SESSION END` | CLI exited (written via `atexit`) |

## Architecture

### `lib/logger.py` (new file)

Owns a module-level `_logger` instance. Exposes:

- `init_session()` — creates `~/.pdfmagick/`, opens the session log file, writes `SESSION START`, registers `close()` via `atexit`. Called once from `main.py` at startup.
- `log(event_type, message)` — writes one timestamped line to the open log file. Safe to call from any lib file.
- `close()` — writes `SESSION END`, flushes, and closes the file. Called automatically by `atexit`; never needs to be called manually.

### `main.py` changes

- Call `init_session()` after the welcome message.
- Log `INPUT` after each `input()` prompt.
- Log `SUCCESS` when an operation returns a result string (menu mode).
- Log `AI_RESPONSE` after `process_command()` returns its reply text (AI mode).
- Log `ERROR` in the `except Exception` handler.
- Log `CANCELLED` in `KeyboardInterrupt` handlers mid-operation.

### `lib/*.py` changes (12 files)

Each operation file adds `from lib.logger import log` and:
- One `log("OPERATION", ...)` call at the point where the operation begins executing (after validation, before file I/O).
- One `log("FAILURE", ...)` call at each `return f"Error: ..."` site, logging the error message before returning it.

Files affected:

- `split.py`, `merge.py`, `rotate.py`, `reorder.py`, `delete_pages.py`
- `extract.py`, `insert.py`, `password_remover.py`
- `convert.py`, `encrypt.py`, `compress.py`
- `agent.py` (logs each tool wrapper call)

## Error Handling

- If the log directory or file cannot be created (e.g. permissions), the CLI prints a one-line warning and continues without logging. Logging failure must never crash the tool.
- `log()` calls outside an active session (before `init_session()` or after `close()`) are silently ignored.

## Out of Scope

- Log rotation or size limits (files are small; one per session).
- User-configurable log location.
- Structured/machine-readable formats (JSON, CSV).
- Logging internal AI agent reasoning/thinking steps (only tool calls and final responses are logged).
