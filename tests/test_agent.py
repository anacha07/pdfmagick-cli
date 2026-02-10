import unittest
from unittest.mock import patch
import os
import sys

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lib import agent

class TestAgentPWDWrappers(unittest.TestCase):

    @patch('lib.agent.os.path.isfile', return_value=False)
    def test_tool_split_pdf_file_not_found(self, mock_isfile):
        result = agent.tool_split_pdf(input_file='non_existent.pdf')
        self.assertIn("Error: The file 'non_existent.pdf' was not found", result)

    @patch('lib.agent.os.path.isfile', return_value=True)
    @patch('lib.agent.split_pdf')
    def test_tool_split_pdf_valid(self, mock_split, mock_isfile):
        # Case 1: No range string -> split_mode '1'
        agent.tool_split_pdf(input_file='test.pdf')
        mock_split.assert_called_with(input_file='test.pdf', output_folder=None, split_mode='1', range_string=None)
        
        # Case 2: Range string -> split_mode '2'
        agent.tool_split_pdf(input_file='test.pdf', range_string='1-3')
        mock_split.assert_called_with(input_file='test.pdf', output_folder=None, split_mode='2', range_string='1-3')

    @patch('lib.agent.os.path.isdir', return_value=False)
    def test_tool_merge_all_folder_not_found(self, mock_isdir):
        result = agent.tool_merge_all_files_in_folder(input_folder='non_existent')
        self.assertIn("Error: The folder 'non_existent' does not exist", result)

    @patch('lib.agent.os.path.isdir', return_value=True)
    @patch('lib.agent.merge_pdfs')
    def test_tool_merge_all_valid(self, mock_merge, mock_isdir):
        agent.tool_merge_all_files_in_folder(input_folder='folder', output_filename='out.pdf')
        mock_merge.assert_called_with(input_folder='folder', output_filename='out.pdf')

    @patch('lib.agent.merge_specific_files')
    def test_tool_merge_specific(self, mock_merge):
        files = ['a.pdf', 'b.pdf']
        agent.tool_merge_specific_files(file_paths=files, output_filename='out.pdf')
        mock_merge.assert_called_with(file_paths=files, output_filename='out.pdf')

    @patch('lib.agent.os.path.isfile', return_value=False)
    def test_tool_remove_password_file_not_found(self, mock_isfile):
        result = agent.tool_remove_password(input_file='non_existent.pdf', password='pass')
        self.assertIn("Error: The file 'non_existent.pdf' was not found", result)

    @patch('lib.agent.os.path.isfile', return_value=True)
    @patch('lib.agent.remove_password')
    def test_tool_remove_password_valid(self, mock_remove, mock_isfile):
        agent.tool_remove_password(input_file='test.pdf', password='pass', output_folder='out')
        mock_remove.assert_called_with(input_file='test.pdf', password='pass', output_folder='out')

    @patch('lib.agent.os.path.isfile', return_value=False)
    def test_tool_rotate_pdf_file_not_found(self, mock_isfile):
        result = agent.tool_rotate_pdf(input_file='non_existent.pdf', degrees=90)
        self.assertIn("Error: The file 'non_existent.pdf' was not found", result)

    @patch('lib.agent.os.path.isfile', return_value=True)
    @patch('lib.agent.rotate_pdf')
    def test_tool_rotate_pdf_valid(self, mock_rotate, mock_isfile):
        # Case 1: No range -> page_choice '1'
        agent.tool_rotate_pdf(input_file='test.pdf', degrees=90)
        mock_rotate.assert_called_with(input_file='test.pdf', output_folder=None, degrees=90, page_choice='1', page_range_input=None)

        # Case 2: Range -> page_choice '2'
        agent.tool_rotate_pdf(input_file='test.pdf', degrees=90, page_range_input='1-3')
        mock_rotate.assert_called_with(input_file='test.pdf', output_folder=None, degrees=90, page_choice='2', page_range_input='1-3')

if __name__ == '__main__':
    unittest.main()
