import os
from PyPDF2 import PdfReader, PdfWriter
from lib.utils import validate_page_range, get_valid_pdf_path


def insert_pages(target_file=None, source_file=None, insert_after=None,
                 output_folder=None, page_range=None,
                 output_filename=None, overwrite_input=False):
    """Inserts pages from a source PDF into a target PDF."""
    if not target_file:
        print("PDF Page Insert")
        print("Target PDF (the file to insert pages INTO):")
        target_file = get_valid_pdf_path("Enter the path to the target PDF (Ctrl+C to cancel): ")

    if not os.path.isfile(target_file):
        return f"Error: The target file '{target_file}' was not found. Please check the path and try again."

    if not source_file:
        print("Source PDF (the file to take pages FROM):")
        source_file = get_valid_pdf_path("Enter the path to the source PDF (Ctrl+C to cancel): ")

    if not os.path.isfile(source_file):
        return f"Error: The source file '{source_file}' was not found. Please check the path and try again."

    try:
        target_reader = PdfReader(target_file)
        source_reader = PdfReader(source_file)
        target_total = len(target_reader.pages)
        source_total = len(source_reader.pages)

        print(f"Target PDF has {target_total} page(s). Source PDF has {source_total} page(s).")

        # Validate insertion point early (before interactive prompts)
        if insert_after is not None:
            if not (0 <= insert_after <= target_total):
                return f"Error: insert_after must be between 0 and {target_total}."

        # Determine which source pages to insert
        if page_range:
            if not validate_page_range(page_range):
                return f"Error: Invalid page range '{page_range}'."
            source_indices = _parse_page_range(page_range)
            if any(p >= source_total or p < 0 for p in source_indices):
                return f"Error: Source page numbers out of range. The source PDF has {source_total} page(s)."
        else:
            # Ask if user wants all or specific pages
            print("Which pages from the source PDF do you want to insert?")
            print("1. All pages")
            print("2. Specific pages (e.g. 1, 3-5)")
            choice = input("Enter your choice (1 or 2) (Ctrl+C to cancel): ").strip()
            if choice == '2':
                while True:
                    page_range = input(
                        "Enter page ranges from source (e.g. 1, 3-5) (Ctrl+C to cancel): "
                    ).strip()
                    if validate_page_range(page_range):
                        break
                    print("Invalid page range format.")
                source_indices = _parse_page_range(page_range)
            else:
                source_indices = set(range(source_total))

        # Determine insertion point (interactive)
        if insert_after is None:
            while True:
                try:
                    insert_after = int(input(
                        f"Insert after which page? (0 = beginning, {target_total} = end) "
                        f"(Ctrl+C to cancel): "
                    ))
                    if 0 <= insert_after <= target_total:
                        break
                    print(f"Please enter a number between 0 and {target_total}.")
                except ValueError:
                    print("Invalid input. Please enter a number.")

        # Build the new PDF
        writer = PdfWriter()

        # Add target pages before insertion point
        for i in range(insert_after):
            writer.add_page(target_reader.pages[i])

        # Add source pages (in document order)
        for i in range(source_total):
            if i in source_indices:
                writer.add_page(source_reader.pages[i])

        # Add remaining target pages
        for i in range(insert_after, target_total):
            writer.add_page(target_reader.pages[i])

        if overwrite_input:
            output_path = target_file
        else:
            if not output_folder:
                output_folder = input(
                    "Enter the path to the output folder (default: same as target) (Ctrl+C to cancel): "
                ).strip('"')
            if not output_folder:
                output_folder = os.path.dirname(target_file)
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)

            if not output_filename:
                output_filename = f"inserted_{os.path.basename(target_file)}"
            if not output_filename.lower().endswith('.pdf'):
                output_filename += '.pdf'
            output_path = os.path.join(output_folder, output_filename)

        with open(output_path, 'wb') as f:
            writer.write(f)

        return f"Successfully saved PDF with inserted pages to {output_path}"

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
