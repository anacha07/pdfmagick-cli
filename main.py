import os
import sys
from dotenv import load_dotenv

# Determine app directory (handles PyInstaller bundles)
if getattr(sys, 'frozen', False):
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

# Load environment variables from .env file next to the executable/script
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
from lib.compress import compress_pdf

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
    print("8. Insert Pages")
    print("9. Convert Images to PDF")
    print("10. Convert Word to PDF")
    print("11. Add Password")
    print("12. Compress PDF")
    print("13. Exit")

def main():
    print("Welcome to PDF Magick!")
    print("I can help you split, merge, rotate, reorder, delete, extract, insert, convert, encrypt, compress, or unlock PDFs.")
    
    if not os.environ.get("GOOGLE_API_KEY"):
        print("\nNo API key found. Enter your Google API key to enable AI features.")
        try:
            api_key = input("API Key (or Ctrl+C to skip): ").strip()
            if api_key:
                os.environ["GOOGLE_API_KEY"] = api_key
                # Persist to .env so it's available on next run
                from dotenv import set_key
                env_path = os.path.join(APP_DIR, ".env")
                set_key(env_path, "GOOGLE_API_KEY", api_key)
                print("API key saved to .env file.")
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

    # Main interaction loop
    while True:
        try:
            if process_command:
                print("\nHow can I help you today? (or type 'menu' for options, 'exit' to quit) (Ctrl+C to cancel)")
                try:
                    user_input = input("> ").strip()
                except KeyboardInterrupt:
                    print("\nGoodbye!")
                    break
            else:
                print_menu()
                try:
                    user_input = input("Enter your choice (1-9) (Ctrl+C to cancel): ").strip()
                except KeyboardInterrupt:
                    print("\nGoodbye!")
                    break

            if user_input.lower() in ['exit', 'quit', '13']:
                print("Goodbye!")
                break
                
            if user_input.lower() == 'menu' or (not process_command and user_input == ''):
                print_menu()
                choice = input("Enter your choice (1-9) (Ctrl+C to cancel): ")
                if choice == '1':
                    split_pdf()
                elif choice == '2':
                    merge_pdfs()
                elif choice == '3':
                    remove_password()
                elif choice == '4':
                    rotate_pdf()
                elif choice == '5':
                    reorder_pdf()
                elif choice == '6':
                    delete_pages()
                elif choice == '7':
                    extract_pages()
                elif choice == '8':
                    insert_pages()
                elif choice == '9':
                    images = input("Enter image paths (separated by comma): ").split(',')
                    images = [img.strip() for img in images if img.strip()]
                    print(convert_images_to_pdf(images))
                elif choice == '10':
                    docx = input("Enter Word file path: ").strip()
                    print(convert_docx_to_pdf(docx))
                elif choice == '11':
                    pdf = input("Enter PDF file path: ").strip()
                    pwd = input("Enter Password: ").strip()
                    print(add_password(pdf, pwd))
                elif choice == '12':
                    pdf = input("Enter PDF file path: ").strip()
                    print(compress_pdf(pdf))
                elif choice == '13':
                    print("Goodbye!")
                    break
                else:
                    print("Invalid choice.")
                continue

            # Check for legacy numeric input directly
            if user_input in [str(i) for i in range(1, 13)]:
                 if user_input == '1':
                    split_pdf()
                 elif user_input == '2':
                    merge_pdfs()
                 elif user_input == '3':
                    remove_password()
                 elif user_input == '4':
                    rotate_pdf()
                 elif user_input == '5':
                    reorder_pdf()
                 elif user_input == '6':
                    delete_pages()
                 elif user_input == '7':
                    extract_pages()
                 elif user_input == '8':
                    insert_pages()
                 elif user_input == '9':
                    images = input("Enter image paths (separated by comma): ").split(',')
                    images = [img.strip() for img in images if img.strip()]
                    print(convert_images_to_pdf(images))
                 elif user_input == '10':
                    docx = input("Enter Word file path: ").strip()
                    print(convert_docx_to_pdf(docx))
                 elif user_input == '11':
                    pdf = input("Enter PDF file path: ").strip()
                    pwd = input("Enter Password: ").strip()
                    print(add_password(pdf, pwd))
                 elif user_input == '12':
                    pdf = input("Enter PDF file path: ").strip()
                    print(compress_pdf(pdf))
                 continue

            if process_command:
                print("Thinking...")
                response = process_command(user_input)
                print(response)
            else:
                print("Invalid choice. Please enter a number between 1 and 9.")
        except KeyboardInterrupt:
            print("\nOperation cancelled. Returning to menu.")
            continue
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            continue


if __name__ == "__main__":
    main()
