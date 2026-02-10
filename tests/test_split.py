import unittest
from unittest.mock import patch, MagicMock, mock_open
import os
import sys

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lib.split import split_pdf

class TestSplit(unittest.TestCase):

    @patch('lib.split.os.path.isfile', return_value=False)
    @patch('lib.split.get_valid_pdf_path', return_value='test.pdf')
    def test_split_pdf_file_not_found_with_arg(self, mock_get_path, mock_isfile):
        # Even if path is provided, if isfile returns False, it should error
        result = split_pdf(input_file='non_existent.pdf')
        self.assertIn("Error: The file 'non_existent.pdf' was not found", result)

    @patch('lib.split.os.path.isfile', return_value=True)
    @patch('lib.split.os.path.exists')
    @patch('lib.split.os.makedirs')
    @patch('lib.split.PdfReader')
    @patch('lib.split.PdfWriter')
    @patch('builtins.open', new_callable=mock_open)
    def test_split_pdf_mode_1_all_pages(self, mock_file, mock_writer_inv, mock_reader_inv, mock_makedirs, mock_exists, mock_isfile):
        # Setup mocks
        mock_exists.return_value = True # Output folder exists
        
        mock_reader = MagicMock()
        mock_reader.pages = ['page1', 'page2'] # 2 pages
        mock_reader_inv.return_value = mock_reader
        
        mock_writer = MagicMock()
        mock_writer_inv.return_value = mock_writer

        # Call split_pdf with mode 1
        result = split_pdf(input_file='test.pdf', output_folder='out', split_mode='1')
        
        # Verify
        self.assertIn("Successfully split test.pdf into individual pages", result)
        self.assertEqual(mock_writer.add_page.call_count, 2) # Added 2 pages
        
    @patch('lib.split.os.path.isfile', return_value=True)
    @patch('lib.split.os.path.exists', return_value=True) 
    def test_split_pdf_mode_2_custom_range_arg(self, mock_exists, mock_isfile):
        # Verify placeholder behavior for mode 2 when passed as arg
        result = split_pdf(input_file='test.pdf', output_folder='out', split_mode='2', range_string='1-3')
        self.assertIn("Splitting pages 1-3 of test.pdf into out", result)

    @patch('lib.split.input', return_value='') # Simulate pressing Enter (default)
    @patch('lib.split.os.path.isfile', return_value=True)
    @patch('lib.split.os.path.exists')
    @patch('lib.split.os.makedirs')
    @patch('lib.split.PdfReader')
    @patch('lib.split.PdfWriter')
    @patch('builtins.open', new_callable=mock_open)
    def test_split_pdf_interactive_default(self, mock_file, mock_writer_inv, mock_reader_inv, mock_makedirs, mock_exists, mock_isfile, mock_input):
        # Setup mocks
        mock_exists.return_value = True 
        mock_reader = MagicMock()
        mock_reader.pages = ['page1']
        mock_reader_inv.return_value = mock_reader
        mock_writer = MagicMock()
        mock_writer_inv.return_value = mock_writer

        # Call split_pdf without mode
        result = split_pdf(input_file='test.pdf', output_folder='out')
        
        # Should simulate pressing enter -> split_mode '1'
        self.assertIn("Successfully split test.pdf into individual pages", result)
        self.assertEqual(mock_writer.add_page.call_count, 1)

    @patch('lib.split.input', return_value='1-3') # Simulate entering range
    @patch('lib.split.os.path.isfile', return_value=True)
    @patch('lib.split.os.path.exists', return_value=True)
    def test_split_pdf_interactive_custom(self, mock_exists, mock_isfile, mock_input):
        # Call split_pdf without mode
        result = split_pdf(input_file='test.pdf', output_folder='out')
        
        # Should simulate entering '1-3' -> split_mode '2', range_string '1-3'
        self.assertIn("Splitting pages 1-3 of test.pdf into out", result)

if __name__ == '__main__':
    unittest.main()
