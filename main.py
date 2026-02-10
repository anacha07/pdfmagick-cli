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

def print_menu():
    print("\n--- Menu ---")
    print("1. Split a PDF")
    print("2. Merge PDFs")
    print("3. Remove Password")
    print("4. Rotate PDF")
    print("5. Exit")

def main():
    print("Welcome to PDF Magick!")
    print("I can help you split, merge, rotate, or unlock PDFs.")
    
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
                    user_input = input("Enter your choice (1-5) (Ctrl+C to cancel): ").strip()
                except KeyboardInterrupt:
                    print("\nGoodbye!")
                    break

            if user_input.lower() in ['exit', 'quit', '5']:
                print("Goodbye!")
                break
                
            if user_input.lower() == 'menu':
                print_menu()
                choice = input("Enter your choice (1-5) (Ctrl+C to cancel): ")
                if choice == '1':
                    split_pdf()
                elif choice == '2':
                    merge_pdfs()
                elif choice == '3':
                    remove_password()
                elif choice == '4':
                    rotate_pdf()
                elif choice == '5':
                    print("Goodbye!")
                    break
                else:
                    print("Invalid choice.")
                continue

            # Check for legacy numeric input directly
            if user_input in ['1', '2', '3', '4']:
                 if user_input == '1':
                    split_pdf()
                 elif user_input == '2':
                    merge_pdfs()
                 elif user_input == '3':
                    remove_password()
                 elif user_input == '4':
                    rotate_pdf()
                 continue

            if process_command:
                print("Thinking...")
                response = process_command(user_input)
                print(response)
            else:
                print("Invalid choice. Please enter a number between 1 and 5.")
        except KeyboardInterrupt:
            print("\nOperation cancelled. Returning to menu.")
            continue
        except Exception as e:
            print(f"\nAn error occurred: {e}")
            continue


if __name__ == "__main__":
    main()
