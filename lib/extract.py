import os
from PyPDF2 import PdfReader, PdfWriter
from lib.utils import validate_page_range, get_valid_pdf_path


def extract_pages(input_file=None, output_folder=None, page_range=None,
                  output_filename=None):
    """Extracts specified pages from a PDF into a new file."""
    if not input_file:
        print("PDF Page Extract")
        input_file = get_valid_pdf_path()

    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found. Please check the path and try again."

    try:
        reader = PdfReader(input_file)
        total_pages = len(reader.pages)
        print(f"The PDF has {total_pages} page(s).")

        if not page_range:
            while True:
                page_range = input(
                    "Enter the pages to extract (e.g. 1-3, 5) (Ctrl+C to cancel): "
                ).strip()
                if validate_page_range(page_range):
                    break
                print("Invalid page range format. Please use comma-separated numbers or ranges (e.g., 1-3, 5).")
        else:
            if not validate_page_range(page_range):
                return f"Error: Invalid page range '{page_range}'."

        # Parse pages to extract (0-indexed set)
        pages_to_extract = _parse_page_range(page_range)

        # Validate page numbers are within range
        if any(p >= total_pages or p < 0 for p in pages_to_extract):
            return f"Error: Page numbers out of range. The PDF has {total_pages} page(s)."

        if not output_folder:
            output_folder = input(
                "Enter the path to the output folder (default: same as input) (Ctrl+C to cancel): "
            ).strip('"')
        if not output_folder:
            output_folder = os.path.dirname(input_file)
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)

        if not output_filename:
            output_filename = f"extracted_{os.path.basename(input_file)}"
        if not output_filename.lower().endswith('.pdf'):
            output_filename += '.pdf'
        output_path = os.path.join(output_folder, output_filename)

        writer = PdfWriter()
        # Add pages in the order they appear in the original PDF
        for i, page in enumerate(reader.pages):
            if i in pages_to_extract:
                writer.add_page(page)

        with open(output_path, 'wb') as f:
            writer.write(f)

        return f"Successfully extracted pages to {output_path}"

    except Exception as e:
        return f"An error occurred: {e}"


def _parse_page_range(range_string):
    """Parses a page range string into a set of 0-indexed page numbers."""
    pages = set()
    parts = range_string.split(',')
    for part in parts:
        part = part.strip()
        if '-' in part:
            start, end = map(int, part.split('-'))
            pages.update(range(start - 1, end))  # 0-indexed
        else:
            pages.add(int(part) - 1)  # 0-indexed
    return pages
