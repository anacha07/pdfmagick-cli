import unittest
from unittest.mock import patch, MagicMock, mock_open
import os
import sys

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lib.extract import extract_pages


class TestExtract(unittest.TestCase):

    @patch('lib.extract.os.path.isfile', return_value=False)
    @patch('lib.extract.get_valid_pdf_path', return_value='test.pdf')
    def test_extract_file_not_found(self, mock_get_path, mock_isfile):
        result = extract_pages(input_file='non_existent.pdf')
        self.assertIn("Error: The file 'non_existent.pdf' was not found", result)

    @patch('lib.extract.os.path.isfile', return_value=True)
    @patch('lib.extract.os.path.exists', return_value=True)
    @patch('lib.extract.os.makedirs')
    @patch('lib.extract.PdfReader')
    @patch('lib.extract.PdfWriter')
    @patch('builtins.open', new_callable=mock_open)
    def test_extract_specific_pages(self, mock_file, mock_writer_cls,
                                     mock_reader_cls, mock_makedirs,
                                     mock_exists, mock_isfile):
        page1 = MagicMock()
        page2 = MagicMock()
        page3 = MagicMock()
        page4 = MagicMock()
        mock_reader = MagicMock()
        mock_reader.pages = [page1, page2, page3, page4]
        mock_reader_cls.return_value = mock_reader

        mock_writer = MagicMock()
        mock_writer_cls.return_value = mock_writer

        # Extract pages 1 and 3
        result = extract_pages(input_file='test.pdf', output_folder='out',
                               page_range='1, 3')

        self.assertIn("Successfully extracted pages", result)
        calls = mock_writer.add_page.call_args_list
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0][0][0], page1)
        self.assertEqual(calls[1][0][0], page3)

    @patch('lib.extract.os.path.isfile', return_value=True)
    @patch('lib.extract.PdfReader')
    def test_extract_pages_out_of_range(self, mock_reader_cls, mock_isfile):
        mock_reader = MagicMock()
        mock_reader.pages = [MagicMock()]  # 1 page
        mock_reader_cls.return_value = mock_reader

        result = extract_pages(input_file='test.pdf', output_folder='out',
                               page_range='5')

        self.assertIn("Error: Page numbers out of range", result)

    @patch('lib.extract.os.path.isfile', return_value=True)
    @patch('lib.extract.os.path.exists', return_value=True)
    @patch('lib.extract.os.makedirs')
    @patch('lib.extract.PdfReader')
    @patch('lib.extract.PdfWriter')
    @patch('builtins.open', new_callable=mock_open)
    def test_extract_range(self, mock_file, mock_writer_cls,
                           mock_reader_cls, mock_makedirs,
                           mock_exists, mock_isfile):
        page1 = MagicMock()
        page2 = MagicMock()
        page3 = MagicMock()
        mock_reader = MagicMock()
        mock_reader.pages = [page1, page2, page3]
        mock_reader_cls.return_value = mock_reader

        mock_writer = MagicMock()
        mock_writer_cls.return_value = mock_writer

        # Extract pages 2-3
        result = extract_pages(input_file='test.pdf', output_folder='out',
                               page_range='2-3')

        self.assertIn("Successfully extracted pages", result)
        calls = mock_writer.add_page.call_args_list
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0][0][0], page2)
        self.assertEqual(calls[1][0][0], page3)


if __name__ == '__main__':
    unittest.main()
