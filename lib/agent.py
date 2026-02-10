import os
import warnings

# Fail early if no API key — main.py catches ImportError and disables AI mode
if not os.environ.get("GOOGLE_API_KEY"):
    raise ImportError("GOOGLE_API_KEY not set")

# Suppress Pydantic V1 compatibility warning from langchain on newer Python versions
warnings.filterwarnings("ignore", message=".*Core Pydantic V1 functionality isn't compatible.*")

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langchain_core.tools import StructuredTool
from google import genai
from lib.split import split_pdf
from lib.merge import merge_pdfs, merge_specific_files
from lib.password_remover import remove_password
from lib.rotate import rotate_pdf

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

# Define Tools - use StructuredTool for better schema definition
tools = [
    StructuredTool.from_function(tool_split_pdf),
    StructuredTool.from_function(tool_merge_all_files_in_folder),
    StructuredTool.from_function(tool_merge_specific_files),
    StructuredTool.from_function(tool_remove_password),
    StructuredTool.from_function(tool_rotate_pdf),
]

SYSTEM_PROMPT_TEMPLATE = (
    "You are a helpful assistant that manages PDF files. "
    "Use the available tools to split, merge, rotate, or remove passwords from PDFs based on the user's request. "
    "CRITICAL: You must construct full absolute file paths. "
    "If the user says 'Downloads', assume '{downloads_path}'. "
    "IMPORTANT: When the user asks to split a PDF without specifying pages, "
    "split ALL pages into individual files by calling the split tool without a range_string. "
    "Do NOT ask the user for clarification—just do the split. "
    "Only ask for a range if the user's request is ambiguous about WHICH file to split, not HOW to split. "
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
