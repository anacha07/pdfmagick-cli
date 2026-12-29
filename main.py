import os
import sys
from dotenv import load_dotenv

# Determine app directory (handles PyInstaller bundles)
IS_FROZEN = getattr(sys, 'frozen', False)
if IS_FROZEN:
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

ENV_FILENAME = "pdfmagick.env"
ENV_PATH = os.path.join(APP_DIR, ENV_FILENAME)

# Load environment variables next to the executable/script.
# Frozen builds only read pdfmagick.env to avoid colliding with other tools' .env files.
if os.path.exists(ENV_PATH):
    load_dotenv(ENV_PATH)
elif not IS_FROZEN:
    load_dotenv(os.path.join(APP_DIR, ".env"))

from lib.split import split_pdf
from lib.merge import merge_pdfs
from lib.password_remover import remove_password
from lib.rotate import rotate_pdf
from lib.reorder import reorder_pdf
from lib.delete_pages import delete_pages
from lib.extract import extract_pages
from lib.insert import insert_pages
from lib.convert import convert_images_to_pdf, convert_docx_to_pdf
from lib.encrypt import add_password
from lib.compress import compress_pdf, prompt_compression_level
from lib.logger import init_session, configure_library_logging, log as _log
from lib.batch import (
    batch_remove_password,
    batch_add_password,
    batch_rotate_pdf,
    batch_compress_pdf,
    batch_convert_docx_to_pdf,
    batch_split_pdf,
)

def print_menu():
    print("\n--- Menu ---")
    print("1. Split a PDF")
    print("2. Merge PDFs")
    print("3. Remove Password")
    print("4. Rotate PDF")
    print("5. Reorder Pages")
    print("6. Delete Pages")
    print("7. Extract Pages")
    print("8. Insert Pages")
    print("9. Convert Images to PDF")
    print("10. Convert Word to PDF")
    print("11. Add Password")
    print("12. Compress PDF")
    print("13. Exit")

def _wants_batch():
    choice = input("Process a single file or all files in a folder? (1=single, 2=folder, default 1) (Ctrl+C to cancel): ").strip()
    return choice == '2'

def _batch_split():
    folder = input("Enter the path to the folder containing PDFs to split (Ctrl+C to cancel): ").strip('"')
    range_input = input("Enter page ranges to split by (e.g. 1-3, 5), or press Enter to split all pages individually (Ctrl+C to cancel): ").strip()
    result = batch_split_pdf(input_folder=folder, range_string=range_input or None)
    print(result)
    return result

def _batch_remove_password():
    folder = input("Enter the path to the folder containing PDFs to unlock (Ctrl+C to cancel): ").strip('"')
    password = input("Enter the password (Ctrl+C to cancel): ").strip()
    result = batch_remove_password(input_folder=folder, password=password)
    print(result)
    return result

def _batch_rotate():
    folder = input("Enter the path to the folder containing PDFs to rotate (Ctrl+C to cancel): ").strip('"')
    while True:
        try:
            degrees = int(input("Enter rotation degrees (90, 180, 270) (Ctrl+C to cancel): "))
            if degrees in [90, 180, 270]:
                break
            print("Invalid choice. Please enter 90, 180, or 270.")
        except ValueError:
            print("Invalid input. Please enter a number.")
    range_input = input("Enter page ranges to rotate (e.g. 1, 3-5), or press Enter to rotate all pages (Ctrl+C to cancel): ").strip()
    result = batch_rotate_pdf(input_folder=folder, degrees=degrees, page_range_input=range_input or None)
    print(result)
    return result

def _batch_convert_docx():
    folder = input("Enter the path to the folder containing Word documents (Ctrl+C to cancel): ").strip('"')
    result = batch_convert_docx_to_pdf(input_folder=folder)
    print(result)
    return result

def _batch_add_password():
    folder = input("Enter the path to the folder containing PDFs to encrypt (Ctrl+C to cancel): ").strip('"')
    password = input("Enter the password (Ctrl+C to cancel): ").strip()
    result = batch_add_password(input_folder=folder, password=password)
    print(result)
    return result

def _batch_compress():
    folder = input("Enter the path to the folder containing PDFs to compress (Ctrl+C to cancel): ").strip('"')
    level = prompt_compression_level()
    result = batch_compress_pdf(input_folder=folder, level=level)
    print(result)
    return result

def _log_result(result):
    if result and not result.startswith(("Error", "An error")):
        _log("SUCCESS", result)

def dispatch_choice(choice):
    """Handles a numeric menu choice. Returns 'exit' if the user chose to quit, None otherwise."""
    if choice == '1':
        _log_result(_batch_split() if _wants_batch() else split_pdf())
    elif choice == '2':
        _log_result(merge_pdfs())
    elif choice == '3':
        _log_result(_batch_remove_password() if _wants_batch() else remove_password())
    elif choice == '4':
        _log_result(_batch_rotate() if _wants_batch() else rotate_pdf())
    elif choice == '5':
        _log_result(reorder_pdf())
    elif choice == '6':
        _log_result(delete_pages())
    elif choice == '7':
        _log_result(extract_pages())
    elif choice == '8':
        _log_result(insert_pages())
    elif choice == '9':
        images = input("Enter image paths (separated by comma): ").split(',')
        images = [img.strip() for img in images if img.strip()]
        result = convert_images_to_pdf(images)
        print(result)
        _log_result(result)
    elif choice == '10':
        if _wants_batch():
            _log_result(_batch_convert_docx())
        else:
            docx = input("Enter Word file path: ").strip()
            result = convert_docx_to_pdf(docx)
            print(result)
            _log_result(result)
    elif choice == '11':
        if _wants_batch():
            _log_result(_batch_add_password())
        else:
            pdf = input("Enter PDF file path: ").strip()
            pwd = input("Enter Password: ").strip()
            result = add_password(pdf, pwd)
            print(result)
            _log_result(result)
    elif choice == '12':
        if _wants_batch():
            _log_result(_batch_compress())
        else:
            pdf = input("Enter PDF file path: ").strip('"')
            result = compress_pdf(pdf)
            print(result)
            _log_result(result)
    elif choice == '13':
        return 'exit'
    else:
        print("Invalid choice.")
    return None

def main():
    configure_library_logging()
    print("Welcome to PDF Magick!")
    print("I can help you split, merge, rotate, reorder, delete, extract, insert, convert, encrypt, compress, or unlock PDFs.")

    if not os.environ.get("GOOGLE_API_KEY"):
        print("\nNo API key found. Enter your Google API key to enable AI features.")
        try:
            api_key = input("API Key (or Ctrl+C to skip): ").strip()
            if api_key:
                os.environ["GOOGLE_API_KEY"] = api_key
                # Persist to pdfmagick.env so it's available on next run
                from dotenv import set_key
                set_key(ENV_PATH, "GOOGLE_API_KEY", api_key)
                print(f"API key saved to {ENV_PATH}.")
        except KeyboardInterrupt:
            print()  # newline after ^C

    # Try to import agent (fails if no API key)
    try:
        from lib.agent import process_command
        # If API key is not set, disable process_command
        if not os.environ.get("GOOGLE_API_KEY"):
             process_command = None
    except ImportError:
        process_command = None

    if not process_command:
        print("Natural language features disabled. Using menu mode.")
    else:
        override_model = os.environ.get("GEMINI_MODEL", "").strip()
        if override_model:
            print(f"Using model override from GEMINI_MODEL: {override_model} (preferred; will fall back if unavailable).")

    _mode = "AI" if process_command else "menu"
    init_session(_mode)

    # Main interaction loop
    chat_history = []
    while True:
        try:
            if process_command:
                print("\nHow can I help you today? (or type 'menu' for options, 'exit' to quit) (Ctrl+C to cancel)")
                try:
                    user_input = input("> ").strip()
                    _log("INPUT", user_input)
                except KeyboardInterrupt:
                    print("\nGoodbye!")
                    break
            else:
                print_menu()
                try:
                    user_input = input("Enter your choice (1-9) (Ctrl+C to cancel): ").strip()
                    _log("INPUT", user_input)
                except KeyboardInterrupt:
                    print("\nGoodbye!")
                    break

            if user_input.lower() in ['exit', 'quit', '13']:
                print("Goodbye!")
                break

            if user_input.lower() == 'menu' or (not process_command and user_input == ''):
                print_menu()
                choice = input("Enter your choice (1-9) (Ctrl+C to cancel): ")
                _log("INPUT", choice)
                if dispatch_choice(choice) == 'exit':
                    print("Goodbye!")
                    break
                continue

            # Check for legacy numeric input directly
            if user_input in [str(i) for i in range(1, 13)]:
                dispatch_choice(user_input)
                continue

            if process_command:
                print("Thinking...")
                response = process_command(user_input, history=chat_history)
                print(response)
                _log("AI_RESPONSE", response)
                if not response.startswith("AI Error:"):
                    chat_history.append(("human", user_input))
                    chat_history.append(("ai", response))
                    chat_history = chat_history[-10:]
            else:
                print("Invalid choice. Please enter a number between 1 and 9.")
        except KeyboardInterrupt:
            print("\nOperation cancelled. Returning to menu.")
            _log("CANCELLED", "operation cancelled by user")
            continue
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            _log("ERROR", str(e))
            continue


if __name__ == "__main__":
    main()
