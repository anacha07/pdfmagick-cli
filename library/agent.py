import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain.prompts import ChatPromptTemplate
from langchain.tools import StructuredTool
from library.split import split_pdf
from library.merge import merge_pdfs
from library.password_remover import remove_password
from library.rotate import rotate_pdf

# Define wrapper functions for tools to match StructuredTool requirements
# These wrappers map the tool arguments to the library function arguments

def tool_split_pdf(input_file: str, output_folder: str = None, range_string: str = None):
    """
    Splits a PDF file. 
    If range_string is provided (e.g., '1-3, 5, 7-9'), splits specific pages.
    If range_string is NOT provided, splits ALL pages into individual files.
    """
    split_mode = '2' if range_string else '1'
    return split_pdf(input_file=input_file, output_folder=output_folder, split_mode=split_mode, range_string=range_string)

def tool_merge_pdfs(input_folder: str, output_filename: str = "merged.pdf"):
    """
    Merges all PDF and Image files in the specified input_folder into a single PDF.
    """
    return merge_pdfs(input_folder=input_folder, output_filename=output_filename)

def tool_remove_password(input_file: str, password: str, output_folder: str = None):
    """
    Removes the password from an encrypted PDF file.
    """
    return remove_password(input_file=input_file, password=password, output_folder=output_folder)

def tool_rotate_pdf(input_file: str, degrees: int, output_folder: str = None, page_range_input: str = None):
    """
    Rotates pages in a PDF file.
    degrees: The angle to rotate (90, 180, 270).
    page_range_input: Optional string specifying pages to rotate (e.g., '1, 3-5'). If omitted, rotates ALL pages.
    """
    page_choice = '2' if page_range_input else '1'
    return rotate_pdf(input_file=input_file, output_folder=output_folder, degrees=degrees, page_choice=page_choice, page_range_input=page_range_input)

# Define Tools
tools = [
    StructuredTool.from_function(tool_split_pdf),
    StructuredTool.from_function(tool_merge_pdfs),
    StructuredTool.from_function(tool_remove_password),
    StructuredTool.from_function(tool_rotate_pdf),
]

def process_command(text):
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return "Error: GOOGLE_API_KEY environment variable not set."

    try:
        llm = ChatGoogleGenerativeAI(model="gemini-pro", google_api_key=api_key)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful assistant that manages PDF files. Use the available tools to split, merge, or remove passwords from PDFs based on the user's request. If you can't satisfy the request with the tools, explain why."),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}"),
        ])

        agent = create_tool_calling_agent(llm, tools, prompt)
        agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

        result = agent_executor.invoke({"input": text})
        return result['output']

    except Exception as e:
        return f"AI Error: {e}"
