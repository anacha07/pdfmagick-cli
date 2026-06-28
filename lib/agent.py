import os
import warnings

# Suppress Pydantic V1 compatibility warning from langchain on newer Python versions
warnings.filterwarnings("ignore", message=".*Core Pydantic V1 functionality isn't compatible.*")

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langchain_core.tools import StructuredTool
from google import genai
from PyPDF2 import PdfReader
from lib.split import split_pdf
from lib.merge import merge_pdfs, merge_specific_files
from lib.password_remover import remove_password
from lib.rotate import rotate_pdf
from lib.reorder import reorder_pdf
from lib.delete_pages import delete_pages
from lib.extract import extract_pages
from lib.insert import insert_pages
from lib.convert import convert_images_to_pdf, convert_docx_to_pdf
from lib.encrypt import add_password
from lib.compress import compress_pdf

# Define wrapper functions for tools
# These wrappers map the tool arguments to the library function arguments

def tool_split_pdf(input_file: str, output_folder: str = None, range_string: str = None):
    """
    Splits a PDF file into individual page files.
    By default (when range_string is omitted), splits ALL pages into separate files.
    Only provide range_string if the user explicitly asks for specific pages (e.g., '1-3, 5, 7-9').
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found. Please check the path and try again."
    split_mode = '2' if range_string else '1'
    if not output_folder:
        output_folder = os.path.join(os.path.expanduser("~"), "Downloads")
    return split_pdf(input_file=input_file, output_folder=output_folder, split_mode=split_mode, range_string=range_string)

def tool_merge_all_files_in_folder(input_folder: str, output_filename: str = "merged.pdf"):
    """
    Merges ALL PDF, Image, and Word document (DOCX/DOC) files in the specified input_folder into a single PDF.
    Use this when the user wants to merge everything in a folder.
    """
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."
    # Default output path to Downloads to avoid prompt
    output_path = os.path.join(os.path.expanduser("~"), "Downloads")
    return merge_pdfs(input_folder=input_folder, output_path=output_path, output_filename=output_filename)

def tool_merge_specific_files(file_paths: list[str], output_filename: str = "merged.pdf"):
    """
    Merges specific PDF, Image, or Word document (DOCX/DOC) files into a single PDF.
    file_paths: A list of full absolute paths to the files to merge (e.g., ['C:/Users/user/Downloads/a.pdf', 'C:/Users/user/Downloads/b.pdf']).
    Use this when the user names specific files they want to merge.
    """
    return merge_specific_files(file_paths=file_paths, output_filename=output_filename)

def tool_remove_password(input_file: str, password: str, output_folder: str = None):
    """
    Removes the password from an encrypted PDF file.
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found. Please check the path and try again."
    if not output_folder:
        output_folder = os.path.join(os.path.expanduser("~"), "Downloads")
    # Default filename to avoid prompt
    output_filename = f"unlocked_{os.path.basename(input_file)}"
    return remove_password(input_file=input_file, password=password, output_folder=output_folder, output_filename=output_filename)

def tool_rotate_pdf(input_file: str, degrees: int, output_folder: str = None, page_range_input: str = None):
    """
    Rotates pages in a PDF file.
    degrees: The angle to rotate (90, 180, 270).
    page_range_input: Optional string specifying pages to rotate (e.g., '1, 3-5'). If omitted, rotates ALL pages.
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found. Please check the path and try again."
    if not output_folder:
        output_folder = os.path.dirname(input_file)
    page_choice = '2' if page_range_input else '1'
    return rotate_pdf(input_file=input_file, output_folder=output_folder, degrees=degrees, page_choice=page_choice, page_range_input=page_range_input)

def tool_reorder_pdf(input_file: str, page_order: str, output_folder: str = None,
                     output_filename: str = None, overwrite_input: bool = False):
    """
    Rearranges the pages of a PDF file in a new order.
    Use this when the user wants to reorder, rearrange, or shuffle pages in a PDF.
    input_file: Full absolute path to the PDF file.
    page_order: Comma-separated page numbers in the desired new order (e.g., '3, 1, 2').
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found."
    if not output_folder and not overwrite_input:
        output_folder = os.path.dirname(input_file)
    return reorder_pdf(input_file=input_file, output_folder=output_folder,
                       page_order=page_order, output_filename=output_filename,
                       overwrite_input=overwrite_input)

def tool_delete_pages(input_file: str, page_range: str, output_folder: str = None,
                      output_filename: str = None, overwrite_input: bool = False):
    """
    Deletes (removes) specified pages from a PDF file.
    Use this when the user wants to delete, remove, or drop pages from a PDF.
    input_file: Full absolute path to the PDF file.
    page_range: Pages to delete, e.g. '1-3, 5' to delete pages 1 through 3 and page 5.
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found."
    if not output_folder and not overwrite_input:
        output_folder = os.path.dirname(input_file)
    return delete_pages(input_file=input_file, output_folder=output_folder,
                        page_range=page_range, output_filename=output_filename,
                        overwrite_input=overwrite_input)

def tool_extract_pages(input_file: str, page_range: str, output_folder: str = None,
                       output_filename: str = None):
    """
    Extracts specified pages from a PDF into a new, separate PDF file.
    Use this when the user wants to extract, pull out, or copy specific pages from a PDF.
    input_file: Full absolute path to the PDF file.
    page_range: Pages to extract, e.g. '1-3, 5'.
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found."
    if not output_folder:
        output_folder = os.path.dirname(input_file)
    return extract_pages(input_file=input_file, output_folder=output_folder,
                         page_range=page_range, output_filename=output_filename)

def tool_insert_pages(target_file: str, source_file: str, insert_after: int = -1,
                      page_range: str = None, output_folder: str = None,
                      output_filename: str = None, overwrite_input: bool = False):
    """
    Inserts all (or specific) pages from a source PDF into a target PDF.
    Use this when the user wants to insert, add, append, or combine pages from one PDF into another at a specific position.
    target_file: Full absolute path to the target PDF (the file pages are inserted INTO).
    source_file: Full absolute path to the source PDF (the file pages are taken FROM).
    insert_after: Page number in target after which to insert. 0 = insert at the very beginning. -1 or omit = append at the very end. For example, insert_after=2 inserts after page 2.
    page_range: Optional. Which pages from the source to insert (e.g., '1-3'). If omitted, ALL source pages are inserted.
    """
    if not os.path.isfile(target_file):
        return f"Error: The target file '{target_file}' was not found."
    if not os.path.isfile(source_file):
        return f"Error: The source file '{source_file}' was not found."
    if not output_folder and not overwrite_input:
        output_folder = os.path.dirname(target_file)
    # If insert_after is -1, determine end-of-document
    if insert_after == -1:
        try:
            reader = PdfReader(target_file)
            insert_after = len(reader.pages)
        except Exception:
            insert_after = 0  # fallback
    # Default to all source pages to avoid interactive prompt
    if not page_range:
        try:
            source_reader = PdfReader(source_file)
            page_range = f"1-{len(source_reader.pages)}"
        except Exception:
            page_range = "1"
    return insert_pages(target_file=target_file, source_file=source_file,
                        insert_after=insert_after, output_folder=output_folder,
                        page_range=page_range, output_filename=output_filename,
                        overwrite_input=overwrite_input)

def tool_convert_images_to_pdf(image_paths: list[str], output_filename: str = "converted.pdf"):
    """
    Converts a list of image files (PNG, JPG, JPEG) into a single PDF file.
    image_paths: List of full absolute paths to the images.
    """
    return convert_images_to_pdf(image_paths=image_paths, output_filename=output_filename)

def tool_convert_docx_to_pdf(input_file: str):
    """
    Converts a Word document (DOCX) to a PDF file.
    input_file: Full absolute path to the DOCX file.
    """
    return convert_docx_to_pdf(docx_path=input_file)

def tool_add_password(input_file: str, password: str):
    """
    Adds a password to a PDF file (encrypts it).
    input_file: Full absolute path to the PDF.
    password: The password to set.
    """
    return add_password(input_file=input_file, password=password)

def tool_compress_pdf(input_file: str):
    """
    Compresses a PDF file to reduce its file size.
    input_file: Full absolute path to the PDF.
    """
    return compress_pdf(input_file=input_file)

# Define Tools - use StructuredTool for better schema definition
tools = [
    StructuredTool.from_function(tool_split_pdf),
    StructuredTool.from_function(tool_merge_all_files_in_folder),
    StructuredTool.from_function(tool_merge_specific_files),
    StructuredTool.from_function(tool_remove_password),
    StructuredTool.from_function(tool_rotate_pdf),
    StructuredTool.from_function(tool_reorder_pdf),
    StructuredTool.from_function(tool_delete_pages),
    StructuredTool.from_function(tool_extract_pages),
    StructuredTool.from_function(tool_insert_pages),
    StructuredTool.from_function(tool_convert_images_to_pdf),
    StructuredTool.from_function(tool_convert_docx_to_pdf),
    StructuredTool.from_function(tool_add_password),
    StructuredTool.from_function(tool_compress_pdf),
]

SYSTEM_PROMPT_TEMPLATE = (
    "You are a helpful assistant that manages PDF files. "
    "IMPORTANT: All tool names start with 'tool_'. You MUST use the exact tool names listed below. "
    "Do NOT invent or shorten tool names. The available tools are: "
    "1) tool_split_pdf — split a PDF into individual pages or by custom ranges. "
    "2) tool_merge_all_files_in_folder — merge all files in a folder into one PDF. "
    "3) tool_merge_specific_files — merge specific named files into one PDF. "
    "4) tool_remove_password — remove password from an encrypted PDF. "
    "5) tool_rotate_pdf — rotate pages in a PDF. "
    "6) tool_reorder_pdf — rearrange pages in a PDF in a new order. "
    "7) tool_delete_pages — delete specific pages from a PDF. "
    "8) tool_extract_pages — extract specific pages into a new PDF. "
    "9) tool_insert_pages — insert pages from one PDF into another at a given position (use insert_after=-1 to append at the end). "
    "10) tool_convert_images_to_pdf — convert a list of images (PNG, JPG) to a single PDF. "
    "11) tool_convert_docx_to_pdf — convert a Word document (DOCX) to PDF. "
    "12) tool_add_password — add a password to (encrypt) a PDF. "
    "13) tool_compress_pdf — compress a PDF to reduce file size. "
    "CRITICAL: You must construct full absolute file paths. "
    "If the user says 'Downloads', assume '{downloads_path}'. "
    "IMPORTANT: When the user asks to split a PDF without specifying pages, "
    "split ALL pages into individual files by calling the split tool without a range_string. "
    "Do NOT ask the user for clarification—just do the split. "
    "Only ask for a range if the user's request is ambiguous about WHICH file to split, not HOW to split. "
    "When the user wants to insert or append a PDF into another, use tool_insert_pages. "
    "If you can't satisfy the request with the tools, explain why."
)


def get_available_model(api_key):
    """
    Finds the best available Gemini model that has usage quota.
    """
    try:
        client = genai.Client(api_key=api_key)
    except Exception as e:
        print(f"Error initializing GenAI client: {e}")
        return "gemini-2.5-flash"
    
    # Priority list of models to try
    priority_models = [
        "gemini-3.0-flash",
        "gemini-2.5-flash-lite",
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-1.5-flash",
        "gemini-1.5-pro",
        "gemini-pro"
    ]
    
    print("Checking model availability...")
    
    try:
        # List models using the new SDK
        # client.models.list() returns an iterator of Model objects
        available_models = [m.name.replace("models/", "") for m in client.models.list()]
        
        for model_name in priority_models:
            if model_name in available_models:
                print(f"Selected model: {model_name}")
                return model_name
                
        # If no priority models match, try to find any gemini model
        for model_name in available_models:
            if "gemini" in model_name:
                 print(f"Selected fallback model: {model_name}")
                 return model_name
                
    except Exception as e:
        print(f"Error listing models: {e}")
        
    # Fallback to a default if everything fails (let langchain handle the error)
    print("Warning: Could not verify any model. Defaulting to gemini-2.5-flash.")
    return "gemini-2.5-flash"


def process_command(text):
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return "Error: GOOGLE_API_KEY environment variable not set."

    try:
        user_home = os.path.expanduser("~").replace("\\", "/")
        downloads_path = f"{user_home}/Downloads"

        system_prompt = SYSTEM_PROMPT_TEMPLATE.format(downloads_path=downloads_path)
        model_name = get_available_model(api_key)
        llm = ChatGoogleGenerativeAI(model=model_name, google_api_key=api_key)
        agent = create_agent(llm, tools, system_prompt=system_prompt)

        result = agent.invoke({"messages": [("human", text)]})

        # Extract the final AI message content
        return result["messages"][-1].content
    
    except Exception as e:
        return f"AI Error: {e}"
