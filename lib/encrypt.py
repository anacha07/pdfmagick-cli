import os
from PyPDF2 import PdfReader, PdfWriter

def add_password(input_file: str, password: str, output_folder: str = None, output_filename: str = None):
    """
    Encrypts a PDF file with a password.
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found."
        
    if not output_folder:
        output_folder = os.path.dirname(input_file)
        
    if not output_filename:
        output_filename = f"protected_{os.path.basename(input_file)}"
        
    output_path = os.path.join(output_folder, output_filename)
    
    try:
        reader = PdfReader(input_file)
        writer = PdfWriter()
        
        for page in reader.pages:
            writer.add_page(page)
            
        writer.encrypt(password)
        
        with open(output_path, "wb") as f:
            writer.write(f)
            
        return f"Successfully encrypted PDF: {output_path}"
    except Exception as e:
        return f"Error adding password: {e}"
