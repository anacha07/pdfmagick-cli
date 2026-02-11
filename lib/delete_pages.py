import os
from PyPDF2 import PdfReader, PdfWriter
from lib.utils import validate_page_range, get_valid_pdf_path


def delete_pages(input_file=None, output_folder=None, page_range=None,
                 output_filename=None, overwrite_input=False):
    """Removes specified pages from a PDF."""
    if not input_file:
        print("PDF Page Delete")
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
                    "Enter the pages to delete (e.g. 1-3, 5) (Ctrl+C to cancel): "
                ).strip()
                if validate_page_range(page_range):
                    break
                print("Invalid page range format. Please use comma-separated numbers or ranges (e.g., 1-3, 5).")
        else:
            if not validate_page_range(page_range):
                return f"Error: Invalid page range '{page_range}'."

        # Parse pages to delete (convert to 0-indexed set)
        pages_to_delete = _parse_page_range(page_range)

        # Validate page numbers are within range
        if any(p >= total_pages or p < 0 for p in pages_to_delete):
            return f"Error: Page numbers out of range. The PDF has {total_pages} page(s)."

        if len(pages_to_delete) >= total_pages:
            return "Error: Cannot delete all pages from the PDF."

        writer = PdfWriter()
        for i, page in enumerate(reader.pages):
            if i not in pages_to_delete:
                writer.add_page(page)

        if overwrite_input:
            output_path = input_file
        else:
            if not output_folder:
                output_folder = input(
                    "Enter the path to the output folder (default: same as input) (Ctrl+C to cancel): "
                ).strip('"')
            if not output_folder:
                output_folder = os.path.dirname(input_file)
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)

            if not output_filename:
                output_filename = f"trimmed_{os.path.basename(input_file)}"
            if not output_filename.lower().endswith('.pdf'):
                output_filename += '.pdf'
            output_path = os.path.join(output_folder, output_filename)

        with open(output_path, 'wb') as f:
            writer.write(f)

        return f"Successfully saved trimmed PDF to {output_path}"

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
