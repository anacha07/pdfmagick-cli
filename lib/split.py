import os
from pypdf import PdfReader, PdfWriter
from lib.utils import validate_page_range, get_valid_pdf_path

def split_pdf(input_file=None, output_folder=None, split_mode=None, range_string=None):
    if not input_file:
        print("PDF Splitter")
        input_file = get_valid_pdf_path()
    
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found. Please check the path and try again."

    if not output_folder:
        output_folder = input("Enter the path to the output folder (default: Downloads): ").strip('"')

    if not output_folder:
        output_folder = os.path.join(os.path.expanduser("~"), "Downloads")

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    if not split_mode:
        if range_string:
            split_mode = '2'
        else:
            print("Enter page ranges (e.g., 1-3, 5) or press Enter to split all pages individually:")
            user_input = input("(Ctrl+C to cancel): ").strip()
            
            if user_input:
                split_mode = '2'
                range_string = user_input if validate_page_range(user_input) else None
                if not range_string:
                    print("Invalid page range format. Please use comma-separated numbers or ranges (e.g., 1-3, 5).")
            else:
                split_mode = '1'
    
    if split_mode == '1':
        try:
            with open(input_file, 'rb') as f:
                reader = PdfReader(f)
                for i, page in enumerate(reader.pages):
                    writer = PdfWriter()
                    writer.add_page(page)
                    output_filename = os.path.join(output_folder, f"page_{i + 1}.pdf")
                    with open(output_filename, 'wb') as out:
                        writer.write(out)
            return f"Successfully split {input_file} into individual pages in {output_folder}"
        except FileNotFoundError:
            return f"Error: The file {input_file} was not found."
        except Exception as e:
            return f"An error occurred: {e}"
    elif split_mode == '2':
        if not range_string:
            range_string = _prompt_for_ranges()
        elif not validate_page_range(range_string):
            # Never prompt here: AI and batch mode pass the range in
            return f"Error: Invalid page range '{range_string}'. Use comma-separated numbers or ranges (e.g., 1-3, 5)."
        return _split_by_ranges(input_file, output_folder, range_string)


def _prompt_for_ranges():
    while True:
        range_string = input("Enter the custom page ranges (e.g., 1-3, 5, 7-9) (Ctrl+C to cancel): ").strip()
        if validate_page_range(range_string):
            return range_string
        print("Invalid page range format. Please use comma-separated numbers or ranges (e.g., 1-3, 5).")


def _split_by_ranges(input_file, output_folder, range_string):
    """Writes one PDF per comma-separated range. Pages outside every range are skipped."""
    ranges = []
    for part in range_string.split(','):
        bounds = [int(number) for number in part.split('-')]
        ranges.append((bounds[0], bounds[-1]))

    try:
        reader = PdfReader(input_file)
        total_pages = len(reader.pages)
        # Check every range before writing, so a bad one leaves no partial output
        if any(end > total_pages for _, end in ranges):
            return f"Error: Page numbers out of range. The PDF has {total_pages} page(s)."

        filenames = []
        included = set()
        for start, end in ranges:
            writer = PdfWriter()
            for number in range(start, end + 1):
                writer.add_page(reader.pages[number - 1])
                included.add(number)
            filename = f"page_{start}.pdf" if start == end else f"pages_{start}-{end}.pdf"
            with open(os.path.join(output_folder, filename), 'wb') as out:
                writer.write(out)
            filenames.append(filename)
    except Exception as e:
        return f"An error occurred: {e}"

    result = f"Successfully split {input_file} into {', '.join(filenames)} in {output_folder}"
    skipped = [str(n) for n in range(1, total_pages + 1) if n not in included]
    if skipped:
        result += f". Pages not included: {', '.join(skipped)}"
    return result
