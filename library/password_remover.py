import os
from PyPDF2 import PdfReader, PdfWriter

def remove_password(input_file=None, password=None, output_folder=None, output_filename=None):
    if not input_file:
        print("PDF Password Remover")
        input_file = input("Enter the path to the protected PDF file: ").strip('"')
    
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found. Please check the path and try again."

    if not password:
        password = input("Enter the password: ")
    
    if not output_folder:
        output_folder = input("Enter the path to the output folder (default: Downloads): ").strip('"')

    if not output_folder:
        output_folder = os.path.join(os.path.expanduser("~"), "Downloads")

    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    if not output_filename:
        output_filename = input("Enter the name of the output file (default: unlocked.pdf): ") or "unlocked.pdf"

    if not output_filename.lower().endswith(".pdf"):
        output_filename += ".pdf"

    output_file = os.path.join(output_folder, output_filename)

    try:
        reader = PdfReader(input_file)
        
        if reader.is_encrypted:
            if reader.decrypt(password) == 0:
                return "Error: Incorrect password."
        else:
            print("Info: File is not encrypted.")

        writer = PdfWriter()
        for page in reader.pages:
            writer.add_page(page)

        with open(output_file, 'wb') as f:
            writer.write(f)
        
        return f"Successfully removed password. Saved to {output_file}"

    except FileNotFoundError:
        return f"Error: The file {input_file} was not found."
    except Exception as e:
        return f"An error occurred: {e}"
