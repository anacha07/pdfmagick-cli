# PDF Magick CLI

PDF Magick is an AI-first command-line interface (CLI) tool designed to simplify PDF manipulation tasks using plain English. Whether you need to split documents, merge multiple files into one, rotate pages, reorder, delete, extract, or insert pages, PDF Magick allows you to perform complex operations through simple natural language commands.

## Features

- **Split PDFs**: Break down a PDF into individual pages or extract specific page ranges (e.g., 1-5, 8, 11-13).
- **Merge Files**: Combine multiple PDFs, images (PNG, JPG), or Word documents (DOCX) into a single PDF file.
- **Rotate Pages**: Rotate PDF pages by 90, 180, or 270 degrees. Apply to all pages or specific ones.
- **Reorder Pages**: Rearrange pages in any order (e.g., move page 3 to the front).
- **Delete Pages**: Remove specific pages or page ranges from a PDF.
- **Extract Pages**: Pull out specific pages into a new, separate PDF file.
- **Insert Pages**: Insert pages from one PDF into another at any position — beginning, end, or after a specific page.
- **Remove Passwords**: Unlock password-protected PDFs (password required).
- **AI-Powered Assistant**: Interact with the tool using natural language commands powered by Google's Gemini models. Just tell it what you want to do!

## Prerequisites

- **Python**: Python 3.8 or higher is required.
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

To use the AI-powered assistant, you must set the `GOOGLE_API_KEY` environment variable.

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
        *(When running from source with `python main.py`, a `.env` file is also supported as a fallback. The built executable reads and writes only `pdfmagick.env` so it won't collide with other tools sharing the same folder on `PATH`.)*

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
    -   Type `menu` to see the classic numeric menu.

2.  **Classic Menu Mode**:
    -   If no API key is set, or if you type `menu` in AI mode.
    -   Choose an option from the numbered menu (1-9) to perform specific tasks.
    -   Follow the interactive prompts to select files and options.

### Tips
-   **File Paths**: You can drag and drop files into the terminal to paste their full paths.
-   **Cancellation**: Press `Ctrl+C` at any prompt to cancel the operation and return to the main menu.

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

- **Your API key, your account**: The tool uses your own Google API key. Any context shared with the LLM (such as file names and directory paths) is sent only to your own account with the LLM provider — nothing is uploaded to any third-party server.
- **PDF contents never leave your system**: The LLM is used solely to understand your intent and convert it into a series of actions. Only file names and paths are sent to the model — the actual contents of your PDFs are processed entirely on your local machine.
