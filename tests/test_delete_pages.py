import unittest
from unittest.mock import patch, MagicMock, mock_open
import os
import sys

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lib.delete_pages import delete_pages


class TestDeletePages(unittest.TestCase):

    @patch('lib.delete_pages.os.path.isfile', return_value=False)
    @patch('lib.delete_pages.get_valid_pdf_path', return_value='test.pdf')
    def test_delete_pages_file_not_found(self, mock_get_path, mock_isfile):
        result = delete_pages(input_file='non_existent.pdf')
        self.assertIn("Error: The file 'non_existent.pdf' was not found", result)

    @patch('lib.delete_pages.os.path.isfile', return_value=True)
    @patch('lib.delete_pages.os.path.exists', return_value=True)
    @patch('lib.delete_pages.os.makedirs')
    @patch('lib.delete_pages.PdfReader')
    @patch('lib.delete_pages.PdfWriter')
    @patch('builtins.open', new_callable=mock_open)
    def test_delete_specific_pages(self, mock_file, mock_writer_cls,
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

        # Delete page 2 (index 1)
        result = delete_pages(input_file='test.pdf', output_folder='out',
                              page_range='2')

        self.assertIn("Successfully saved trimmed PDF", result)
        # Only pages 1 and 3 should be added
        calls = mock_writer.add_page.call_args_list
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0][0][0], page1)
        self.assertEqual(calls[1][0][0], page3)

    @patch('lib.delete_pages.os.path.isfile', return_value=True)
    @patch('lib.delete_pages.PdfReader')
    def test_delete_all_pages_error(self, mock_reader_cls, mock_isfile):
        mock_reader = MagicMock()
        mock_reader.pages = [MagicMock(), MagicMock()]  # 2 pages
        mock_reader_cls.return_value = mock_reader

        result = delete_pages(input_file='test.pdf', output_folder='out',
                              page_range='1-2')

        self.assertIn("Error: Cannot delete all pages", result)

    @patch('lib.delete_pages.os.path.isfile', return_value=True)
    @patch('lib.delete_pages.PdfReader')
    def test_delete_pages_out_of_range(self, mock_reader_cls, mock_isfile):
        mock_reader = MagicMock()
        mock_reader.pages = [MagicMock(), MagicMock()]  # 2 pages
        mock_reader_cls.return_value = mock_reader

        result = delete_pages(input_file='test.pdf', output_folder='out',
                              page_range='5')

        self.assertIn("Error: Page numbers out of range", result)


if __name__ == '__main__':
    unittest.main()
