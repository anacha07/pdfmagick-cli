import os
from PyPDF2 import PdfReader, PdfWriter
from lib.utils import get_valid_pdf_path


def reorder_pdf(input_file=None, output_folder=None, page_order=None,
                output_filename=None, overwrite_input=False):
    """Rearranges pages in a PDF according to the specified order."""
    if not input_file:
        print("PDF Page Reorder")
        input_file = get_valid_pdf_path()

    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found. Please check the path and try again."

    try:
        reader = PdfReader(input_file)
        total_pages = len(reader.pages)
        print(f"The PDF has {total_pages} page(s).")

        if not page_order:
            while True:
                page_order = input(
                    f"Enter the new page order as comma-separated numbers "
                    f"(e.g. 3, 1, 2) (Ctrl+C to cancel): "
                ).strip()
                if _validate_page_order(page_order, total_pages):
                    break
                print(f"Invalid page order. Use numbers 1-{total_pages}, comma-separated.")
        else:
            if not _validate_page_order(page_order, total_pages):
                return (f"Error: Invalid page order '{page_order}'. "
                        f"Use numbers 1-{total_pages}, comma-separated.")

        indices = [int(p.strip()) - 1 for p in page_order.split(',')]

        writer = PdfWriter()
        for idx in indices:
            writer.add_page(reader.pages[idx])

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
                output_filename = f"reordered_{os.path.basename(input_file)}"
            if not output_filename.lower().endswith('.pdf'):
                output_filename += '.pdf'
            output_path = os.path.join(output_folder, output_filename)

        with open(output_path, 'wb') as f:
            writer.write(f)

        return f"Successfully saved reordered PDF to {output_path}"

    except Exception as e:
        return f"An error occurred: {e}"


def _validate_page_order(page_order_str, total_pages):
    """Validates that page_order is a comma-separated list of valid page numbers."""
    if not page_order_str:
        return False
    try:
        pages = [int(p.strip()) for p in page_order_str.split(',')]
        return all(1 <= p <= total_pages for p in pages) and len(pages) > 0
    except ValueError:
        return False
