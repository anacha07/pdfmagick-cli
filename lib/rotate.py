import os
from PyPDF2 import PdfReader, PdfWriter
from lib.utils import validate_page_range, get_valid_pdf_path

def rotate_pdf(input_file=None, output_folder=None, degrees=None, page_choice=None, page_range_input=None):
    if not input_file:
        print("PDF Rotator")
        input_file = get_valid_pdf_path()
    
    if not os.path.exists(input_file):
        return f"Error: The file {input_file} was not found."

    if not output_folder:
        output_folder = input("Enter the path to the output folder (default: same as input): ").strip('"')
    if not output_folder:
        output_folder = os.path.dirname(input_file)
    
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    if not degrees:
        while True:
            try:
                degrees_in = int(input("Enter rotation degrees (90, 180, 270) (Ctrl+C to cancel): "))
                if degrees_in in [90, 180, 270]:
                    degrees = degrees_in
                    break
                else:
                    print("Invalid choice. Please enter 90, 180, or 270.")
            except ValueError:
                print("Invalid input. Please enter a number.")
    
    if not page_choice:
        print("Which pages do you want to rotate?")
        print("1. All pages")
        print("2. Specific pages (e.g. 1, 3-5)")
        page_choice = input("Enter your choice (1 or 2) (Ctrl+C to cancel): ")

    try:
        reader = PdfReader(input_file)
        writer = PdfWriter()
        
        pages_to_rotate = set()
        
        if page_choice == '2':
            if not page_range_input:
                while True:
                    page_range_input = input("Enter page ranges (e.g. 1, 3-5) (Ctrl+C to cancel): ").strip()
                    if validate_page_range(page_range_input):
                        break
                    print("Invalid page range format. Please use comma-separated numbers or ranges (e.g., 1-3, 5).")
            parts = page_range_input.split(',')
            for part in parts:
                part = part.strip()
                if '-' in part:
                    start, end = map(int, part.split('-'))
                    pages_to_rotate.update(range(start - 1, end)) # 0-indexed
                else:
                    pages_to_rotate.add(int(part) - 1) # 0-indexed
        
        for i, page in enumerate(reader.pages):
            # Rotate if choice is '1' (All) OR if index in specific pages
            if page_choice == '1' or i in pages_to_rotate:
                page.rotate(degrees)
            writer.add_page(page)

        output_filename = os.path.join(output_folder, f"rotated_{os.path.basename(input_file)}")
        with open(output_filename, "wb") as f:
            writer.write(f)
            
        return f"Successfully saved rotated PDF to {output_filename}"

    except Exception as e:
        return f"An error occurred: {e}"
