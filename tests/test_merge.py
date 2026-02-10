import unittest
from unittest.mock import patch, MagicMock, mock_open
import os
import sys

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lib.merge import merge_pdfs, merge_specific_files

class TestMerge(unittest.TestCase):

    @patch('lib.merge.os.path.isdir', return_value=False)
    @patch('lib.merge.get_valid_folder_path', return_value='non_existent_folder')
    def test_merge_pdfs_folder_not_found(self, mock_get_path, mock_isdir):
        result = merge_pdfs(input_folder='non_existent_folder')
        self.assertIn("Error: The folder 'non_existent_folder' does not exist", result)

    @patch('lib.merge.os.path.isdir', return_value=True)
    @patch('lib.merge.os.path.exists', return_value=True)
    @patch('lib.merge.os.makedirs')
    @patch('lib.merge.os.listdir', return_value=['file1.pdf', 'file2.pdf'])
    @patch('lib.merge.PdfWriter')
    @patch('lib.merge.PdfReader')
    @patch('builtins.open', new_callable=mock_open)
    def test_merge_pdfs_valid_folder(self, mock_file, mock_reader, mock_writer, mock_makedirs, mock_exists, mock_listdir, mock_isdir):
       
        # Setup mocks
        writer_instance = MagicMock()
        mock_writer.return_value = writer_instance
        
        reader_instance = MagicMock()
        reader_instance.pages = ['page1']
        mock_reader.return_value = reader_instance

        # Call merge_pdfs
        result = merge_pdfs(input_folder='valid_folder', output_path='out', output_filename='merged.pdf')
        
        # Verify
        self.assertIn("Successfully merged files into", result)
        # Should add pages from 2 files
        self.assertEqual(writer_instance.add_page.call_count, 2) 

    @patch('lib.merge.os.path.isdir', return_value=True)
    @patch('lib.merge.os.listdir', return_value=[])
    def test_merge_pdfs_empty_folder(self, mock_listdir, mock_isdir):
        # Provide output_filename to avoid input prompt
        result = merge_pdfs(input_folder='empty_folder', output_path='out', output_filename='merged.pdf')
        self.assertIn("No files found in the input folder", result)

    @patch('lib.merge.os.path.isfile', side_effect=[True, True, False]) # 3rd file missing
    def test_merge_specific_files_missing(self, mock_isfile):
        files = ['file1.pdf', 'file2.pdf', 'missing.pdf']
        result = merge_specific_files(files)
        self.assertIn("Error: The following files were not found", result)
        self.assertIn("missing.pdf", result)

    @patch('lib.merge.os.path.isfile', return_value=True)
    @patch('lib.merge.os.path.exists', return_value=True)
    @patch('lib.merge.os.makedirs')
    @patch('lib.merge.PdfWriter')
    @patch('lib.merge.PdfReader')
    @patch('builtins.open', new_callable=mock_open)
    def test_merge_specific_files_valid(self, mock_file, mock_reader, mock_writer, mock_makedirs, mock_exists, mock_isfile):
        # Setup mocks
        writer_instance = MagicMock()
        mock_writer.return_value = writer_instance
        
        reader_instance = MagicMock()
        reader_instance.pages = ['page1']
        mock_reader.return_value = reader_instance

        files = ['file1.pdf', 'file2.pdf']
        result = merge_specific_files(files, output_folder='out')
        
        self.assertIn("Successfully merged 2 files", result)
        self.assertEqual(writer_instance.add_page.call_count, 2)


if __name__ == '__main__':
    unittest.main()
