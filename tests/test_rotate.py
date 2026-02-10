import unittest
from unittest.mock import patch, MagicMock, mock_open
import os
import sys

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lib.rotate import rotate_pdf

class TestRotate(unittest.TestCase):

    @patch('lib.rotate.os.path.exists', return_value=False)
    @patch('lib.rotate.get_valid_pdf_path', return_value='test.pdf')
    def test_rotate_pdf_file_not_found(self, mock_get_path, mock_exists):
        result = rotate_pdf(input_file='non_existent.pdf')
        self.assertIn("Error: The file non_existent.pdf was not found", result)

    @patch('lib.rotate.os.path.exists', return_value=True)
    @patch('lib.rotate.os.makedirs')
    @patch('lib.rotate.PdfReader')
    @patch('lib.rotate.PdfWriter')
    @patch('builtins.open', new_callable=mock_open)
    def test_rotate_pdf_all_pages(self, mock_file, mock_writer_inv, mock_reader_inv, mock_makedirs, mock_exists):
        # Setup mocks
        mock_reader = MagicMock()
        page_mock = MagicMock()
        mock_reader.pages = [page_mock, page_mock] # 2 pages
        mock_reader_inv.return_value = mock_reader
        
        mock_writer = MagicMock()
        mock_writer_inv.return_value = mock_writer

        # Call rotate_pdf with all pages
        result = rotate_pdf(input_file='test.pdf', output_folder='out', degrees=90, page_choice='1')
        
        # Verify
        self.assertIn("Successfully saved rotated PDF", result)
        self.assertEqual(page_mock.rotate.call_count, 2) # Both pages rotated
        self.assertEqual(mock_writer.add_page.call_count, 2)

    @patch('lib.rotate.os.path.exists', return_value=True)
    @patch('lib.rotate.os.makedirs')
    @patch('lib.rotate.PdfReader')
    @patch('lib.rotate.PdfWriter')
    @patch('builtins.open', new_callable=mock_open)
    def test_rotate_pdf_specific_pages(self, mock_file, mock_writer_inv, mock_reader_inv, mock_makedirs, mock_exists):
        # Setup mocks
        mock_reader = MagicMock()
        page1 = MagicMock()
        page2 = MagicMock()
        page3 = MagicMock()
        mock_reader.pages = [page1, page2, page3] 
        mock_reader_inv.return_value = mock_reader
        
        mock_writer = MagicMock()
        mock_writer_inv.return_value = mock_writer

        # Call rotate_pdf with specific pages (1, 3) -> indices 0, 2
        result = rotate_pdf(input_file='test.pdf', output_folder='out', degrees=180, page_choice='2', page_range_input='1, 3')
        
        # Verify
        self.assertIn("Successfully saved rotated PDF", result)
        self.assertEqual(page1.rotate.call_count, 1)
        self.assertEqual(page2.rotate.call_count, 0) # Page 2 (index 1) checks out
        self.assertEqual(page3.rotate.call_count, 1)
        self.assertEqual(mock_writer.add_page.call_count, 3) # All pages added

if __name__ == '__main__':
    unittest.main()
