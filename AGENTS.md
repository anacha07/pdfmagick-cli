# AGENTS.md

Guidance for AI coding agents working in this repository. See `README.md` for user-facing behavior.

## Commands

```bash
# Install dependencies (Python 3.10+)
pip install -r requirements.txt

# Run in development
python main.py

# Run tests
python -m unittest discover tests
python -m unittest discover tests -v

# Build Windows executable (PyInstaller)
build.bat
```

With `--build-dir <folder>` or the `PDFMAGICK_BUILD_DIR` environment variable, `build.bat` also copies the executable (and, if none exists there yet, the env file) to that folder. This repo is public: never commit machine-specific paths or secrets.

## Architecture

| Path | Role |
| --- | --- |
| `main.py` | Env loading, numbered menu, batch prompts, chat loop |
| `lib/agent.py` | AI mode: tool wrappers, system prompt, Gemini model selection, fallback and cooldowns |
| `lib/<feature>.py` | One standalone module per PDF feature |
| `lib/batch.py` | Folder-wide versions of single-file features |
| `lib/logger.py` | Per-session log in `~/.pdfmagick/`, library warning formatting |
| `lib/state.py` | `pdfmagick_state.json` (model cooldowns), next to the executable or repo root |
| `lib/utils.py` | Path prompts and page-range validation |

### Adding a PDF feature

1. Add the module in `lib/`.
2. Add it to the numbered menu in `main.py` (`print_menu` and `dispatch_choice`).
3. In `lib/agent.py`, add a `tool_*` wrapper, register it as a `StructuredTool`, and list it in `SYSTEM_PROMPT_TEMPLATE`.
4. Add `tests/test_<module>.py`.
5. Update `README.md`.

For a batch version, add it to `lib/batch.py`, wire it up in the same places, and update the list of batch operations in the system prompt.

## Conventions

- Any change to behavior, options, defaults, commands, configuration or architecture, whether to a new or existing feature, updates `README.md` (user-facing) and `AGENTS.md` (agent-facing) in the same commit. Check both before calling the work done; if neither needs a change, say so.
- Keep agent tools granular (one action each). Chain them through the system prompt for multi-step tasks.
- Feature functions return a result string. Failures start with `Error` or `An error`; `run_batch` and `_log_result` rely on that prefix.
- Feature functions prompt for missing arguments, so agent wrappers must pass every argument needed to avoid a blocking `input()`.
- CLI tools and scripts take named parameters (`--config`, `--output`), not positional arguments.

## Gotchas

- **`GOOGLE_API_KEY`** must be set (via `pdfmagick.env`, `.env` in dev, or environment) for AI mode. On first run without it, `main.py` prompts interactively and saves to `pdfmagick.env`.
- **PyInstaller `pdfmagick.env` lookup:** `main.py` uses a `sys.frozen` check to locate `pdfmagick.env` relative to the executable (falling back to `.env` only when running from source). Keep this intact when editing startup logic.
- **`docx2pdf`** requires Microsoft Word (Windows/macOS) or LibreOffice (Linux) installed natively. It is not pure Python.
- **`pycryptodome`** (not `pycrypto`) is required for AES decryption when reading encrypted PDFs via pypdf. Do not swap this dependency.
- **Model names:** `PRIORITY_MODELS` and `DEFAULT_MODEL` in `lib/agent.py` go stale as Google releases and retires models. Check current Gemini documentation before changing them.
