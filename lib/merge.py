import os
import tempfile
from PyPDF2 import PdfReader, PdfWriter
from PIL import Image
from lib.utils import get_valid_folder_path

try:
    from docx2pdf import convert as docx_to_pdf
    DOCX_SUPPORT = True
except ImportError:
    DOCX_SUPPORT = False

def _add_file_to_writer(filepath, pdf_writer):
    """Helper to add a single PDF, image, or DOCX file to a PdfWriter."""
    lower = filepath.lower()
    if lower.endswith(".pdf"):
        try:
            with open(filepath, 'rb') as f:
                pdf_reader = PdfReader(f)
                for page in pdf_reader.pages:
                    pdf_writer.add_page(page)
        except Exception as e:
            print(f"Error reading {os.path.basename(filepath)}: {e}")
    elif lower.endswith((".png", ".jpg", ".jpeg")):
        try:
            with Image.open(filepath) as img:
                img = img.convert('RGB')
                temp_pdf_path = os.path.join(tempfile.gettempdir(), "pdfmagick_temp_img.pdf")
                img.save(temp_pdf_path)
                with open(temp_pdf_path, 'rb') as f:
                    pdf_reader = PdfReader(f)
                    pdf_writer.add_page(pdf_reader.pages[0])
                os.remove(temp_pdf_path)
        except Exception as e:
            print(f"Error converting {os.path.basename(filepath)}: {e}")
    elif lower.endswith((".docx", ".doc")):
        if not DOCX_SUPPORT:
            print(f"Skipping {os.path.basename(filepath)}: DOCX support requires the 'docx2pdf' package. Install it with 'pip install docx2pdf'. Also requires Microsoft Word (Windows/macOS) or LibreOffice (Linux).")
            return
        try:
            temp_pdf_path = os.path.join(tempfile.gettempdir(), "pdfmagick_temp_docx.pdf")
            docx_to_pdf(filepath, temp_pdf_path)
            with open(temp_pdf_path, 'rb') as f:
                pdf_reader = PdfReader(f)
                for page in pdf_reader.pages:
                    pdf_writer.add_page(page)
            os.remove(temp_pdf_path)
        except Exception as e:
            print(f"Error converting {os.path.basename(filepath)}: {e}")


def merge_pdfs(input_folder=None, output_path=None, output_filename=None):
    if not input_folder:
        print("PDF Merger")
        input_folder = get_valid_folder_path("Enter the path to the folder containing files to merge: ")
    
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."

    if not output_path:
        output_path = input("Enter the path to the output folder (default: Downloads): ").strip('"')
    if not output_path:
        output_path = os.path.join(os.path.expanduser("~"), "Downloads")

    if not os.path.exists(output_path):
        os.makedirs(output_path)

    if not output_filename:
        output_filename = input("Enter the name of the output file (default: merged.pdf) (Ctrl+C to cancel): ") or "merged.pdf"

    if not output_filename.lower().endswith(".pdf"):
        output_filename += ".pdf"
    
    output_file = os.path.join(output_path, output_filename)

    files = sorted(os.listdir(input_folder))
    
    if not files:
        return "No files found in the input folder."

    pdf_writer = PdfWriter()

    for filename in files:
        filepath = os.path.join(input_folder, filename)
        _add_file_to_writer(filepath, pdf_writer)

    try:
        with open(output_file, 'wb') as out:
            pdf_writer.write(out)
        return f"Successfully merged files into {output_file}"
    except Exception as e:
        return f"Error writing output file: {e}"


def merge_specific_files(file_paths, output_folder=None, output_filename="merged.pdf"):
    """Merge specific PDF/image files given as a list of full file paths."""
    if not file_paths:
        return "Error: No files were provided to merge."

    # Validate all paths exist before doing any work
    missing = [p for p in file_paths if not os.path.isfile(p)]
    if missing:
        missing_list = "\n  - ".join(missing)
        return f"Error: The following files were not found:\n  - {missing_list}\nPlease check the paths and try again."

    if not output_folder:
        output_folder = os.path.join(os.path.expanduser("~"), "Downloads")

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    if not output_filename.lower().endswith(".pdf"):
        output_filename += ".pdf"

    output_file = os.path.join(output_folder, output_filename)

    pdf_writer = PdfWriter()

    for filepath in file_paths:
        _add_file_to_writer(filepath, pdf_writer)

    try:
        with open(output_file, 'wb') as out:
            pdf_writer.write(out)
        return f"Successfully merged {len(file_paths)} files into {output_file}"
    except Exception as e:
        return f"Error writing output file: {e}"
