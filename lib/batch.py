import os

from lib.password_remover import remove_password
from lib.encrypt import add_password
from lib.rotate import rotate_pdf
from lib.compress import compress_pdf
from lib.convert import convert_docx_to_pdf
from lib.split import split_pdf

PDF_EXTENSIONS = ('.pdf',)
DOCX_EXTENSIONS = ('.docx', '.doc')


def discover_files(folder, extensions):
    """Non-recursive listing of files in folder matching extensions (case-insensitive), sorted by name."""
    extensions = tuple(e.lower() for e in extensions)
    try:
        entries = sorted(os.listdir(folder))
    except OSError:
        return []
    return [
        os.path.join(folder, name)
        for name in entries
        if name.lower().endswith(extensions) and os.path.isfile(os.path.join(folder, name))
    ]


def run_batch(files, process_one, empty_message="No matching files found."):
    """Runs process_one(file) for each file, continuing past failures, and returns a summary string."""
    if not files:
        return empty_message

    lines = []
    success_count = 0
    for f in files:
        basename = os.path.basename(f)
        try:
            result = process_one(f)
        except Exception as e:
            lines.append(f"  [FAIL] {basename}: {e}")
            continue

        if isinstance(result, str) and result.startswith(("Error", "An error")):
            lines.append(f"  [FAIL] {basename}: {result}")
        else:
            success_count += 1
            lines.append(f"  [OK] {basename}: {result}")

    return f"Batch complete: {success_count}/{len(files)} succeeded.\n" + "\n".join(lines)


def batch_remove_password(input_folder, password, output_folder=None):
    """Removes the same password from every PDF in input_folder."""
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."

    files = discover_files(input_folder, PDF_EXTENSIONS)

    def process_one(f):
        out_folder = output_folder or os.path.dirname(f)
        out_filename = f"unlocked_{os.path.basename(f)}"
        return remove_password(input_file=f, password=password, output_folder=out_folder, output_filename=out_filename)

    return run_batch(files, process_one, empty_message=f"No PDF files found in '{input_folder}'.")


def batch_add_password(input_folder, password, output_folder=None):
    """Encrypts every PDF in input_folder with the same password."""
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."

    files = discover_files(input_folder, PDF_EXTENSIONS)

    def process_one(f):
        out_folder = output_folder or os.path.dirname(f)
        out_filename = f"protected_{os.path.basename(f)}"
        return add_password(input_file=f, password=password, output_folder=out_folder, output_filename=out_filename)

    return run_batch(files, process_one, empty_message=f"No PDF files found in '{input_folder}'.")


def batch_rotate_pdf(input_folder, degrees, output_folder=None, page_range_input=None):
    """Rotates every PDF in input_folder by the same degrees (optionally restricted to the same page range)."""
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."

    files = discover_files(input_folder, PDF_EXTENSIONS)
    page_choice = '2' if page_range_input else '1'

    def process_one(f):
        out_folder = output_folder or os.path.dirname(f)
        return rotate_pdf(input_file=f, output_folder=out_folder, degrees=degrees,
                           page_choice=page_choice, page_range_input=page_range_input)

    return run_batch(files, process_one, empty_message=f"No PDF files found in '{input_folder}'.")


def batch_compress_pdf(input_folder, output_folder=None, level=None):
    """Compresses every PDF in input_folder at the given level ('low', 'medium', or 'high')."""
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."

    from lib.compress import format_compression_level_prompt, normalize_compression_level
    normalized_level = normalize_compression_level(level)
    if normalized_level is None:
        if level is None:
            return format_compression_level_prompt()
        return f"Error: Invalid compression level '{level}'. Choose one of: low, medium, high."

    files = discover_files(input_folder, PDF_EXTENSIONS)

    def process_one(f):
        out_folder = output_folder or os.path.dirname(f)
        return compress_pdf(input_file=f, output_folder=out_folder, level=normalized_level)

    return run_batch(files, process_one, empty_message=f"No PDF files found in '{input_folder}'.")


def batch_convert_docx_to_pdf(input_folder, output_folder=None):
    """Converts every DOCX/DOC file in input_folder to PDF."""
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."

    files = discover_files(input_folder, DOCX_EXTENSIONS)

    def process_one(f):
        out_folder = output_folder or os.path.dirname(f)
        return convert_docx_to_pdf(docx_path=f, output_folder=out_folder)

    return run_batch(files, process_one, empty_message=f"No DOCX files found in '{input_folder}'.")


def batch_split_pdf(input_folder, output_folder=None, range_string=None):
    """Splits every PDF in input_folder into pages, each into its own '<name>_pages' subfolder to avoid collisions."""
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."

    files = discover_files(input_folder, PDF_EXTENSIONS)
    split_mode = '2' if range_string else '1'

    def process_one(f):
        stem = os.path.splitext(os.path.basename(f))[0]
        parent = output_folder or os.path.dirname(f)
        sub_output_folder = os.path.join(parent, f"{stem}_pages")
        os.makedirs(sub_output_folder, exist_ok=True)
        return split_pdf(input_file=f, output_folder=sub_output_folder, split_mode=split_mode, range_string=range_string)

    return run_batch(files, process_one, empty_message=f"No PDF files found in '{input_folder}'.")
