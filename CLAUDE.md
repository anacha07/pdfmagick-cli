# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Run in development
python main.py

# Run tests
python -m unittest discover tests
python -m unittest discover tests -v

# Build Windows executable (PyInstaller)
build.bat
```

## Architecture

Features live in `lib/` as standalone modules (one per feature). When adding a new PDF feature, wire it up in **two places**:
1. Numbered menu in `main.py`
2. `StructuredTool` registration in `lib/agent.py` (for AI mode)

Tests go in `tests/test_<module>.py`.

## Gotchas

- **`GOOGLE_API_KEY`** must be set (via `.env` or environment) for AI mode. On first run without it, `main.py` prompts interactively and saves to `.env`.
- **`docx2pdf`** requires Microsoft Word (Windows/macOS) or LibreOffice (Linux) installed natively — it is not pure Python.
- **`pycryptodome`** (not `pycrypto`) is required for AES decryption when reading encrypted PDFs via PyPDF2. Do not swap this dependency.
- **PyInstaller `.env` lookup:** `main.py` uses a `sys.frozen` check to locate `.env` relative to the executable. Keep this intact when editing startup logic.
