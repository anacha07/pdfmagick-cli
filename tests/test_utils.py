import unittest
from unittest.mock import patch
import os
import sys

# Add project root to sys.path so we can import lib
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lib.utils import validate_page_range, get_valid_pdf_path, get_valid_folder_path

class TestUtils(unittest.TestCase):
    def test_validate_page_range_valid(self):
        self.assertTrue(validate_page_range("1-3"))
        self.assertTrue(validate_page_range("1, 3, 5"))
        self.assertTrue(validate_page_range("1-3, 5, 7-9"))
        self.assertTrue(validate_page_range("1"))
        self.assertTrue(validate_page_range(" 1 , 2-3 "))

    def test_validate_page_range_invalid(self):
        self.assertFalse(validate_page_range("a-b"))
        self.assertFalse(validate_page_range("1-b"))
        self.assertFalse(validate_page_range("3-1")) # Start > End
        self.assertFalse(validate_page_range("0")) # Less than 1
        self.assertFalse(validate_page_range("-1"))
        self.assertFalse(validate_page_range(""))
        self.assertFalse(validate_page_range(None))

    @patch('builtins.input', return_value='test.pdf')
    @patch('os.path.isfile', return_value=True)
    def test_get_valid_pdf_path_valid(self, mock_isfile, mock_input):
        self.assertEqual(get_valid_pdf_path(), 'test.pdf')

    @patch('builtins.input', side_effect=['invalid.txt', 'test.pdf'])
    @patch('os.path.isfile', side_effect=[True, True]) 
    def test_get_valid_pdf_path_retry(self, mock_isfile, mock_input):
         # First input: invalid.txt (isfile=True, but not pdf) -> loops
         # Second input: test.pdf (isfile=True, is pdf) -> returns
         self.assertEqual(get_valid_pdf_path(), 'test.pdf')
         self.assertEqual(mock_input.call_count, 2)

    @patch('builtins.input', return_value='test_folder')
    @patch('os.path.isdir', return_value=True)
    def test_get_valid_folder_path_valid(self, mock_isdir, mock_input):
        self.assertEqual(get_valid_folder_path(), 'test_folder')

    @patch('builtins.input', side_effect=['invalid_folder', 'test_folder'])
    @patch('os.path.isdir', side_effect=[False, True])
    def test_get_valid_folder_path_retry(self, mock_isdir, mock_input):
        self.assertEqual(get_valid_folder_path(), 'test_folder')
        self.assertEqual(mock_input.call_count, 2)

if __name__ == '__main__':
    unittest.main()
