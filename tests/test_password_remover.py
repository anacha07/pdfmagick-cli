import unittest
from unittest.mock import patch, MagicMock, mock_open
import os
import sys

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lib.password_remover import remove_password

class TestPasswordRemover(unittest.TestCase):

    @patch('lib.password_remover.os.path.isfile', return_value=False)
    @patch('lib.password_remover.get_valid_pdf_path', return_value='non_existent.pdf')
    def test_remove_password_file_not_found(self, mock_get_path, mock_isfile):
        result = remove_password(input_file='non_existent.pdf')
        self.assertIn("Error: The file 'non_existent.pdf' was not found", result)

    @patch('lib.password_remover.os.path.isfile', return_value=True)
    @patch('lib.password_remover.os.path.exists', return_value=True)
    @patch('lib.password_remover.os.makedirs')
    @patch('lib.password_remover.PdfReader')
    def test_remove_password_incorrect(self, mock_reader, mock_makedirs, mock_exists, mock_isfile):
        # Setup mock reader
        reader_instance = MagicMock()
        reader_instance.is_encrypted = True
        reader_instance.decrypt.return_value = 0 # Failed decryption
        mock_reader.return_value = reader_instance

        result = remove_password(input_file='protected.pdf', password='wrong_password', output_folder='out', output_filename='unlocked.pdf')
        self.assertIn("Error: Incorrect password", result)

    @patch('lib.password_remover.os.path.isfile', return_value=True)
    @patch('lib.password_remover.os.path.exists', return_value=True)
    @patch('lib.password_remover.os.makedirs')
    @patch('lib.password_remover.PdfReader')
    @patch('lib.password_remover.PdfWriter')
    @patch('builtins.open', new_callable=mock_open)
    def test_remove_password_success(self, mock_file, mock_writer, mock_reader, mock_makedirs, mock_exists, mock_isfile):
         # Setup mock reader
        reader_instance = MagicMock()
        reader_instance.is_encrypted = True
        reader_instance.decrypt.return_value = 1 # Successful decryption
        reader_instance.pages = ['page1']
        mock_reader.return_value = reader_instance
        
        # Setup mock writer
        writer_instance = MagicMock()
        mock_writer.return_value = writer_instance

        result = remove_password(input_file='protected.pdf', password='correct_password', output_folder='out', output_filename='unlocked.pdf')
        self.assertIn("Successfully removed password", result)
        self.assertEqual(writer_instance.add_page.call_count, 1)

    @patch('lib.password_remover.os.path.isfile', return_value=True)
    @patch('lib.password_remover.os.path.exists', return_value=True)
    @patch('lib.password_remover.os.makedirs')
    @patch('lib.password_remover.PdfReader')
    @patch('lib.password_remover.PdfWriter')
    @patch('builtins.open', new_callable=mock_open)
    def test_remove_password_not_encrypted(self, mock_file, mock_writer, mock_reader, mock_makedirs, mock_exists, mock_isfile):
         # Setup mock reader
        reader_instance = MagicMock()
        reader_instance.is_encrypted = False
        reader_instance.pages = ['page1']
        mock_reader.return_value = reader_instance
        
        # Setup mock writer
        writer_instance = MagicMock()
        mock_writer.return_value = writer_instance

        result = remove_password(input_file='plain.pdf', password='any', output_folder='out', output_filename='unlocked.pdf')
        
        # Should verify it prints "Info: File is not encrypted" but function returns success msg
        self.assertIn("Successfully removed password", result)

if __name__ == '__main__':
    unittest.main()
