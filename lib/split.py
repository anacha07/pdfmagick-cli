import os
from PyPDF2 import PdfReader, PdfWriter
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
                range_string = user_input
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
        # Placeholder for custom splitting
        if not range_string:
            while True:
                range_string = input("Enter the custom page ranges (e.g., 1-3, 5, 7-9) (Ctrl+C to cancel): ").strip()
                if validate_page_range(range_string):
                    break
                print("Invalid page range format. Please use comma-separated numbers or ranges (e.g., 1-3, 5).")
        
        # Validate if it came from smart prompt
        if not validate_page_range(range_string):
             # If invalid from smart prompt, we could loop or error. 
             # Given the flow, if they entered garbage in smart prompt, we should probably tell them and ask again.
             print("Invalid page range format. Please use comma-separated numbers or ranges (e.g., 1-3, 5).")
             while True:
                range_string = input("Enter the custom page ranges (e.g., 1-3, 5, 7-9) (Ctrl+C to cancel): ").strip()
                if validate_page_range(range_string):
                    break
                print("Invalid page range format. Please use comma-separated numbers or ranges (e.g., 1-3, 5).")

        return f"Splitting pages {range_string} of {input_file} into {output_folder}."
