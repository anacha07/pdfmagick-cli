import os
from PyPDF2 import PdfReader, PdfWriter

def compress_pdf(input_file: str, output_folder: str = None, output_filename: str = None):
    """
    Compresses a PDF file by compressing content streams and removing duplication.
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found."
        
    if not output_folder:
        output_folder = os.path.dirname(input_file)
        
    if not output_filename:
        output_filename = f"compressed_{os.path.basename(input_file)}"
        
    output_path = os.path.join(output_folder, output_filename)
    
    try:
        reader = PdfReader(input_file)
        writer = PdfWriter()
        
        for page in reader.pages:
            # Compress content streams for each page
            page.compress_content_streams()
            writer.add_page(page)
            
        with open(output_path, "wb") as f:
            writer.write(f)
            
        return f"Successfully compressed PDF: {output_path}"
    except Exception as e:
        return f"Error compressing PDF: {e}"
