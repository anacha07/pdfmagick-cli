import os
from PyPDF2 import PdfReader, PdfWriter
from PIL import Image

def merge_pdfs(input_folder=None, output_path=None, output_filename=None):
    if not input_folder:
        print("PDF Merger")
        input_folder = input("Enter the path to the folder containing files to merge: ").strip('"')
    
    if not output_path:
        output_path = input("Enter the path to the output folder (default: Downloads): ").strip('"')
    if not output_path:
        output_path = os.path.join(os.path.expanduser("~"), "Downloads")

    if not os.path.exists(output_path):
        os.makedirs(output_path)

    if not output_filename:
        output_filename = input("Enter the name of the output file (default: merged.pdf): ") or "merged.pdf"

    if not output_filename.lower().endswith(".pdf"):
        output_filename += ".pdf"
    
    output_file = os.path.join(output_path, output_filename)

    if not os.path.isdir(input_folder):
        return "Error: Input folder not found."

    files = sorted(os.listdir(input_folder))
    
    if not files:
        return "No files found in the input folder."

    pdf_writer = PdfWriter()

    for filename in files:
        filepath = os.path.join(input_folder, filename)
        if filename.lower().endswith(".pdf"):
            try:
                with open(filepath, 'rb') as f:
                    pdf_reader = PdfReader(f)
                    for page in pdf_reader.pages:
                        pdf_writer.add_page(page)
            except Exception as e:
                print(f"Error reading {filename}: {e}")
        elif filename.lower().endswith((".png", ".jpg", ".jpeg")):
            try:
                with Image.open(filepath) as img:
                    img = img.convert('RGB')
                    temp_pdf_path = os.path.join(input_folder, "temp.pdf")
                    img.save(temp_pdf_path)
                    with open(temp_pdf_path, 'rb') as f:
                        pdf_reader = PdfReader(f)
                        pdf_writer.add_page(pdf_reader.pages[0])
                    os.remove(temp_pdf_path)
            except Exception as e:
                print(f"Error converting {filename}: {e}")

    try:
        with open(output_file, 'wb') as out:
            pdf_writer.write(out)
        return f"Successfully merged files into {output_file}"
    except Exception as e:
        return f"Error writing output file: {e}"
