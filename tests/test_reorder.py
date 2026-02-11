import unittest
from unittest.mock import patch, MagicMock, mock_open
import os
import sys

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lib.reorder import reorder_pdf


class TestReorder(unittest.TestCase):

    @patch('lib.reorder.os.path.isfile', return_value=False)
    @patch('lib.reorder.get_valid_pdf_path', return_value='test.pdf')
    def test_reorder_file_not_found(self, mock_get_path, mock_isfile):
        result = reorder_pdf(input_file='non_existent.pdf')
        self.assertIn("Error: The file 'non_existent.pdf' was not found", result)

    @patch('lib.reorder.os.path.isfile', return_value=True)
    @patch('lib.reorder.os.path.exists', return_value=True)
    @patch('lib.reorder.os.makedirs')
    @patch('lib.reorder.PdfReader')
    @patch('lib.reorder.PdfWriter')
    @patch('builtins.open', new_callable=mock_open)
    def test_reorder_valid(self, mock_file, mock_writer_cls, mock_reader_cls,
                           mock_makedirs, mock_exists, mock_isfile):
        page1 = MagicMock()
        page2 = MagicMock()
        page3 = MagicMock()
        mock_reader = MagicMock()
        mock_reader.pages = [page1, page2, page3]
        mock_reader_cls.return_value = mock_reader

        mock_writer = MagicMock()
        mock_writer_cls.return_value = mock_writer

        result = reorder_pdf(input_file='test.pdf', output_folder='out',
                             page_order='3, 1, 2')

        self.assertIn("Successfully saved reordered PDF", result)
        # Pages should be added in order: page3, page1, page2
        calls = mock_writer.add_page.call_args_list
        self.assertEqual(calls[0][0][0], page3)
        self.assertEqual(calls[1][0][0], page1)
        self.assertEqual(calls[2][0][0], page2)

    @patch('lib.reorder.os.path.isfile', return_value=True)
    @patch('lib.reorder.PdfReader')
    def test_reorder_invalid_page_order(self, mock_reader_cls, mock_isfile):
        mock_reader = MagicMock()
        mock_reader.pages = [MagicMock(), MagicMock()]  # 2 pages
        mock_reader_cls.return_value = mock_reader

        result = reorder_pdf(input_file='test.pdf', output_folder='out',
                             page_order='1, 5')  # page 5 doesn't exist

        self.assertIn("Error: Invalid page order", result)

    @patch('lib.reorder.os.path.isfile', return_value=True)
    @patch('lib.reorder.os.path.exists', return_value=True)
    @patch('lib.reorder.PdfReader')
    @patch('lib.reorder.PdfWriter')
    @patch('builtins.open', new_callable=mock_open)
    def test_reorder_overwrite_input(self, mock_file, mock_writer_cls,
                                      mock_reader_cls, mock_exists, mock_isfile):
        mock_reader = MagicMock()
        mock_reader.pages = [MagicMock(), MagicMock()]
        mock_reader_cls.return_value = mock_reader
        mock_writer = MagicMock()
        mock_writer_cls.return_value = mock_writer

        result = reorder_pdf(input_file='test.pdf', page_order='2, 1',
                             overwrite_input=True)

        self.assertIn("Successfully saved reordered PDF to test.pdf", result)


if __name__ == '__main__':
    unittest.main()
