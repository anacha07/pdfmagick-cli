import unittest
from unittest.mock import patch, MagicMock, mock_open
import os
import sys
import tempfile
from pypdf import PdfReader, PdfWriter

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


class TestSplitByRange(unittest.TestCase):
    """Uses real PDFs so the tests check what actually lands on disk."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = os.path.join(tmp.name, 'source.pdf')
        self.out = os.path.join(tmp.name, 'out')
        writer = PdfWriter()
        # Page N is 100 + N points wide, so output pages can be identified
        for number in range(1, 7):
            writer.add_blank_page(width=100 + number, height=200)
        writer.write(self.source)

    def split(self, range_string):
        return split_pdf(input_file=self.source, output_folder=self.out,
                         split_mode='2', range_string=range_string)

    def pages_in(self, filename):
        reader = PdfReader(os.path.join(self.out, filename))
        return [int(page.mediabox.width) - 100 for page in reader.pages]

    def test_writes_one_file_per_range(self):
        result = self.split('1-3, 4, 5-6')
        self.assertTrue(result.startswith('Successfully'), result)
        self.assertEqual(sorted(os.listdir(self.out)), ['page_4.pdf', 'pages_1-3.pdf', 'pages_5-6.pdf'])
        self.assertEqual(self.pages_in('pages_1-3.pdf'), [1, 2, 3])
        self.assertEqual(self.pages_in('page_4.pdf'), [4])
        self.assertEqual(self.pages_in('pages_5-6.pdf'), [5, 6])
        self.assertNotIn('not included', result)

    def test_reports_pages_left_out(self):
        result = self.split('2-3, 5')
        self.assertEqual(sorted(os.listdir(self.out)), ['page_5.pdf', 'pages_2-3.pdf'])
        self.assertIn('Pages not included: 1, 4, 6', result)

    def test_overlapping_ranges_are_allowed(self):
        self.split('1-4, 3-6')
        self.assertEqual(self.pages_in('pages_1-4.pdf'), [1, 2, 3, 4])
        self.assertEqual(self.pages_in('pages_3-6.pdf'), [3, 4, 5, 6])

    def test_out_of_range_page_writes_nothing(self):
        result = self.split('1-2, 5-9')
        self.assertTrue(result.startswith('Error'), result)
        self.assertIn('6 page(s)', result)
        self.assertFalse(os.path.exists(self.out) and os.listdir(self.out))

    @patch('lib.split.input', side_effect=AssertionError('must not prompt'))
    def test_invalid_range_argument_returns_error_without_prompting(self, mock_input):
        result = self.split('3-1')
        self.assertTrue(result.startswith('Error'), result)

    @patch('lib.split.input', side_effect=['abc', '1-2'])
    def test_interactive_reprompts_until_range_is_valid(self, mock_input):
        result = split_pdf(input_file=self.source, output_folder=self.out)
        self.assertTrue(result.startswith('Successfully'), result)
        self.assertEqual(os.listdir(self.out), ['pages_1-2.pdf'])


if __name__ == '__main__':
    unittest.main()
