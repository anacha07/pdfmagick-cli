# PDF Magick CLI

PDF Magick is an AI-first command-line interface (CLI) tool designed to simplify PDF manipulation tasks using plain English. Whether you need to split, merge, rotate, reorder, delete, extract, insert, convert, encrypt, compress, or unlock documents, PDF Magick allows you to perform complex operations through simple natural language commands.

## Features

- **Split PDFs**: Break a PDF into individual pages, or into one file per page range (e.g., `1-3, 5, 8-10` makes three files). Ranges don't have to cover every page; unlisted pages are skipped and reported. Use **Extract Pages** to collect pages into a single file.
- **Merge Files**: Combine multiple PDFs, images (PNG, JPG), or Word documents (DOCX, DOC) into a single PDF file.
- **Rotate Pages**: Rotate PDF pages by 90, 180, or 270 degrees. Apply to all pages or specific ones.
- **Reorder Pages**: Rearrange pages in any order (e.g., move page 3 to the front).
- **Delete Pages**: Remove specific pages or page ranges from a PDF.
- **Extract Pages**: Pull out specific pages into a new, separate PDF file.
- **Insert Pages**: Insert pages from one PDF into another at any position — beginning, end, or after a specific page.
- **Remove Passwords**: Unlock password-protected PDFs (password required).
- **Add Passwords**: Encrypt a PDF with a password.
- **Compress PDFs**: Reduce file size at one of three levels: `low` (lossless), `medium` (recompresses images, max 1800px), or `high` (smallest, max 1200px).
- **Convert to PDF**: Turn images (PNG, JPG) or Word documents into PDFs.
- **Batch Processing**: Split, unlock, encrypt, rotate, compress, or convert every matching file in a folder (subfolders are not included).
- **AI-Powered Assistant**: Interact with the tool using natural language commands powered by Google's Gemini models. Just tell it what you want to do!

## Prerequisites

- **Python**: Python 3.10 or higher is required.
- **Google API Key**: To use the AI features, you need a Google Generative AI API key.

## Installation

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/anacha07/pdfmagick-cli.git
    cd pdfmagick-cli
    ```

2.  **Create a Virtual Environment** (Recommended):
    ```bash
    python -m venv venv
    # Windows
    venv\Scripts\activate
    # macOS/Linux
    source venv/bin/activate
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Optional Dependencies**:
    - For DOCX to PDF conversion support, ensure Microsoft Word (Windows/macOS) or LibreOffice (Linux) is installed.

## Configuration (AI Features)

To use the AI-powered assistant, you need to provide `GOOGLE_API_KEY`. If none is found at startup, the tool asks for one and saves it to `pdfmagick.env` (press Enter or `Ctrl+C` to skip and use the menu).

1.  Get an API key from [Google AI Studio](https://aistudio.google.com/).
2.  Set the variable:
    -   **Windows (PowerShell)**:
        ```powershell
        $env:GOOGLE_API_KEY="your_api_key_here"
        ```
    -   **Windows (Command Prompt)**:
        ```cmd
        set GOOGLE_API_KEY=your_api_key_here
        ```
    -   **macOS/Linux**:
        ```bash
        export GOOGLE_API_KEY="your_api_key_here"
        ```
    -   **Persistent Setup**: Copy `.env.example` to `pdfmagick.env` (placed next to `main.py` when running from source, or next to `pdfmagick-cli.exe` when running the built executable) and edit it to add your key:
        ```env
        GOOGLE_API_KEY=your_api_key_here
        # Optional: override automatic model selection
        # GEMINI_MODEL=gemini-4-helium
        ```
        *(When running from source with `python main.py`, a `.env` file is used if there is no `pdfmagick.env`. The built executable reads and writes only `pdfmagick.env` so it won't collide with other tools sharing the same folder on `PATH`.)*

### Model selection

The tool picks a Gemini model automatically, preferring free-tier models. If one is rate limited, out of quota, or unavailable, it falls back to the next and remembers the cooldown in `pdfmagick_state.json` (next to `main.py` or the executable). Set `GEMINI_MODEL` to try a specific model first.

## Usage

### Running with Python

```bash
python main.py
```

### Building and Running the Executable

You can build a standalone executable for easy distribution using PyInstaller.

1.  Ensure `pyinstaller` is installed (included in `requirements.txt`).
2.  Run the build command:

    **Windows (Easy Method):**
    Simply run the included batch file:
    ```cmd
    build.bat
    ```

    **Manual Command:**
    ```bash
    python -m PyInstaller --onefile --name pdfmagick-cli main.py
    ```

3.  The executable (`pdfmagick-cli.exe` on Windows) will be created in the `dist/` folder. You can move this file anywhere and run it without needing Python installed.

    `build.bat` can also copy the executable to a folder of your choice (for example, one on your `PATH`), along with your env file if that folder has none. Pass the folder with `--build-dir`, or set the `PDFMAGICK_BUILD_DIR` environment variable to use it on every build:
    ```cmd
    build.bat --build-dir "C:\Tools"
    ```

### Modes

1.  **AI Assistant Mode (Default)**:
    -   If you have set your `GOOGLE_API_KEY`, the tool starts in conversational mode.
    -   Type your request in plain English.
    -   **Examples**:
        -   "Split 'invoice.pdf' into individual pages."
        -   "Merge all PDFs in my Downloads folder into 'Report.pdf'."
        -   "Rotate pages 1 and 3 of 'scan.pdf' by 90 degrees."
        -   "Reorder pages in 'document.pdf' to 3, 1, 2."
        -   "Delete pages 5-8 from 'report.pdf'."
        -   "Extract pages 1-3 from 'book.pdf' into a new file."
        -   "Insert 'appendix.pdf' at the end of 'report.pdf'."
        -   "Remove the password from 'secure_doc.pdf' using password '1234'."
        -   "Compress 'report.pdf' at medium level."
        -   "Convert every Word document in my Downloads folder to PDF."
    -   Type `menu` to see the classic numeric menu.

2.  **Classic Menu Mode**:
    -   If no API key is set, or if you type `menu` in AI mode.
    -   Choose an option from the numbered menu to perform specific tasks: 1 Split, 2 Merge, 3 Remove Password, 4 Rotate, 5 Reorder, 6 Delete, 7 Extract, 8 Insert, 9 Images to PDF, 10 Word to PDF, 11 Add Password, 12 Compress, 13 Exit.
    -   Options 1, 3, 4, 10, 11, and 12 ask whether to process a single file or a whole folder.
    -   Follow the interactive prompts to select files and options.

### Where output goes

| Operation | Default output folder |
| --- | --- |
| Split, Merge, Remove Password (single file) | Downloads |
| Everything else, including all batch operations | Same folder as the input |

Batch split puts each file's pages in its own `<name>_pages` folder. Splitting a single file writes `page_1.pdf`, `page_2.pdf`, and so on (`pages_1-3.pdf` for a range), replacing files with those names.

### Tips
-   **File Paths**: You can drag and drop files into the terminal to paste their full paths.
-   **Cancellation**: Press `Ctrl+C` during an operation to cancel it and return to the main prompt. At the main prompt, `Ctrl+C` exits.

## Testing

The project includes a comprehensive suite of unit tests to ensure reliability.

To run the tests:

```bash
python -m unittest discover tests
```

To see the name of each test being run, use the verbose flag:

```bash
python -m unittest discover tests -v
```

## Security

This project uses [Gitleaks](https://github.com/gitleaks/gitleaks-action) to automatically scan for secrets on every push and pull request.

## Privacy

- **PDF contents stay on your machine**: All PDF processing is local. The tool does not upload file contents to the model.
- **What is sent to Google in AI mode**: The text you type (including any password you put in a request), the file and folder paths involved, operation results, and recent conversation history go to the Gemini API under your API key. Use menu mode to keep passwords out of these requests.
- **Local session logs**: Each run writes a log to `~/.pdfmagick/`. It records what you type at the main prompt, AI responses, and operation results, so a password typed in an AI request is stored there in plain text. Passwords entered at menu prompts are not logged.
