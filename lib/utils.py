import os

def validate_page_range(range_string):
    """
    Validates a page range string (e.g., '1, 3-5').
    Returns True if valid, False otherwise.
    """
    if not range_string:
        return False
    
    parts = range_string.split(',')
    for part in parts:
        part = part.strip()
        if '-' in part:
            try:
                start, end = map(int, part.split('-'))
                if start > end or start < 1:
                    return False
            except ValueError:
                return False
        else:
            try:
                page_num = int(part)
                if page_num < 1:
                    return False
            except ValueError:
                return False
    return True

def get_valid_pdf_path(prompt="Enter the path to the PDF file (Ctrl+C to cancel): "):
    """
    Prompts the user for a PDF file path until a valid existing file is provided.
    """
    while True:
        file_path = input(prompt).strip('"').strip("'")
        if os.path.isfile(file_path) and file_path.lower().endswith('.pdf'):
            return file_path
        print(f"Error: The file '{file_path}' was not found or is not a PDF. Please try again.")

def get_valid_folder_path(prompt="Enter the path to the folder (Ctrl+C to cancel): "):
    """
    Prompts the user for a folder path until a valid existing folder is provided.
    """
    while True:
        folder_path = input(prompt).strip('"').strip("'")
        if os.path.isdir(folder_path):
            return folder_path
        print(f"Error: The folder '{folder_path}' does not exist. Please try again.")
