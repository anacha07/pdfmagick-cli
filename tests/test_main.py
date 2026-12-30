import io
import os
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import main

# Menu choice -> the single-file function it calls
OPERATIONS = {
    '1': 'split_pdf',
    '2': 'merge_pdfs',
    '3': 'remove_password',
    '4': 'rotate_pdf',
    '5': 'reorder_pdf',
    '6': 'delete_pages',
    '7': 'extract_pages',
    '8': 'insert_pages',
    '9': 'convert_images_to_pdf',
    '10': 'convert_docx_to_pdf',
    '11': 'add_password',
    '12': 'compress_pdf',
}


class TestDispatchChoiceOutput(unittest.TestCase):

    @patch('builtins.input', return_value='file')
    @patch('main._wants_batch', return_value=False)
    def test_every_option_shows_its_result_exactly_once(self, mock_batch, mock_input):
        for choice, function in OPERATIONS.items():
            for message in ('Successfully did it', 'Error: it failed'):
                with self.subTest(choice=choice, message=message):
                    output = io.StringIO()
                    with patch(f'main.{function}', return_value=message), redirect_stdout(output):
                        main.dispatch_choice(choice)
                    self.assertEqual(output.getvalue().count(message), 1)


if __name__ == '__main__':
    unittest.main()
