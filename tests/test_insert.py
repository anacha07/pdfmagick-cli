import unittest
from unittest.mock import patch, MagicMock, mock_open
import os
import sys

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lib.insert import insert_pages


class TestInsert(unittest.TestCase):

    @patch('lib.insert.os.path.isfile', return_value=False)
    @patch('lib.insert.get_valid_pdf_path', return_value='test.pdf')
    def test_insert_target_not_found(self, mock_get_path, mock_isfile):
        result = insert_pages(target_file='missing.pdf', source_file='src.pdf')
        self.assertIn("Error: The target file 'missing.pdf' was not found", result)

    @patch('lib.insert.os.path.isfile', side_effect=lambda f: f != 'missing_src.pdf')
    @patch('lib.insert.get_valid_pdf_path', return_value='test.pdf')
    def test_insert_source_not_found(self, mock_get_path, mock_isfile):
        result = insert_pages(target_file='target.pdf', source_file='missing_src.pdf')
        self.assertIn("Error: The source file 'missing_src.pdf' was not found", result)

    @patch('lib.insert.os.path.isfile', return_value=True)
    @patch('lib.insert.os.path.exists', return_value=True)
    @patch('lib.insert.os.makedirs')
    @patch('lib.insert.PdfReader')
    @patch('lib.insert.PdfWriter')
    @patch('builtins.open', new_callable=mock_open)
    def test_insert_all_pages_after(self, mock_file, mock_writer_cls,
                                     mock_reader_cls, mock_makedirs,
                                     mock_exists, mock_isfile):
        # Target: [T1, T2], Source: [S1, S2], insert after page 1
        t1, t2 = MagicMock(name='T1'), MagicMock(name='T2')
        s1, s2 = MagicMock(name='S1'), MagicMock(name='S2')

        target_reader = MagicMock()
        target_reader.pages = [t1, t2]
        source_reader = MagicMock()
        source_reader.pages = [s1, s2]

        mock_reader_cls.side_effect = [target_reader, source_reader]

        mock_writer = MagicMock()
        mock_writer_cls.return_value = mock_writer

        result = insert_pages(target_file='target.pdf', source_file='src.pdf',
                              insert_after=1, output_folder='out',
                              page_range='1-2')

        self.assertIn("Successfully saved PDF with inserted pages", result)
        # Expected order: T1, S1, S2, T2
        calls = mock_writer.add_page.call_args_list
        self.assertEqual(len(calls), 4)
        self.assertEqual(calls[0][0][0], t1)
        self.assertEqual(calls[1][0][0], s1)
        self.assertEqual(calls[2][0][0], s2)
        self.assertEqual(calls[3][0][0], t2)

    @patch('lib.insert.os.path.isfile', return_value=True)
    @patch('lib.insert.os.path.exists', return_value=True)
    @patch('lib.insert.os.makedirs')
    @patch('lib.insert.PdfReader')
    @patch('lib.insert.PdfWriter')
    @patch('builtins.open', new_callable=mock_open)
    def test_insert_specific_pages(self, mock_file, mock_writer_cls,
                                    mock_reader_cls, mock_makedirs,
                                    mock_exists, mock_isfile):
        # Target: [T1], Source: [S1, S2, S3], insert only S2 after page 0 (beginning)
        t1 = MagicMock(name='T1')
        s1, s2, s3 = MagicMock(name='S1'), MagicMock(name='S2'), MagicMock(name='S3')

        target_reader = MagicMock()
        target_reader.pages = [t1]
        source_reader = MagicMock()
        source_reader.pages = [s1, s2, s3]

        mock_reader_cls.side_effect = [target_reader, source_reader]

        mock_writer = MagicMock()
        mock_writer_cls.return_value = mock_writer

        result = insert_pages(target_file='target.pdf', source_file='src.pdf',
                              insert_after=0, output_folder='out',
                              page_range='2')

        self.assertIn("Successfully saved PDF with inserted pages", result)
        # Expected order: S2, T1
        calls = mock_writer.add_page.call_args_list
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[0][0][0], s2)
        self.assertEqual(calls[1][0][0], t1)

    @patch('lib.insert.os.path.isfile', return_value=True)
    @patch('lib.insert.PdfReader')
    def test_insert_after_out_of_range(self, mock_reader_cls, mock_isfile):
        target_reader = MagicMock()
        target_reader.pages = [MagicMock()]  # 1 page
        source_reader = MagicMock()
        source_reader.pages = [MagicMock()]

        mock_reader_cls.side_effect = [target_reader, source_reader]

        result = insert_pages(target_file='target.pdf', source_file='src.pdf',
                              insert_after=5, output_folder='out')

        self.assertIn("Error: insert_after must be between 0 and 1", result)


if __name__ == '__main__':
    unittest.main()
