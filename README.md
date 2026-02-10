# PDF Magic

PDF Magic is a simple command-line tool for splitting and merging PDF files.

## Features

- **Split PDFs:**
  - Split all pages of a PDF into individual files.
  - Split a PDF based on custom page ranges (e.g., 1-3, 5, 7-9).
- **Merge Files:**
  - Merge multiple files (PDF, PNG, JPG) into a single PDF.
  - The files are merged in ascending order based on their file names.
  - You can specify the input folder, output folder, and the name of the output file.
  - The default name of the output file is "merged.pdf".
- **Remove Password:**
  - Remove password protection from a PDF file.

## Installation

1. Clone this repository or download the source code.
2. Install the required dependencies from the `requirements.txt` file:

   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the tool from your terminal:

```bash
python main.py
```

The tool will guide you through the available options.

## Building an Executable

You can build this tool into a single executable file using `PyInstaller`.

1. Make sure you have `PyInstaller` installed (`pip install pyinstaller`). It is also included in the `requirements.txt` file.

2. Navigate to the `pdfmagic` directory in your terminal.

3. Run the following command:

   ```bash
   python -m PyInstaller --onefile --name pdfmagic main.py
   ```

4. The executable file will be located in the `dist` folder.
