import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lib import batch


class TestDiscoverFiles(unittest.TestCase):

    def test_filters_by_extension_case_insensitive_and_sorts(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ["b.PDF", "a.pdf", "notes.txt", "c.pdf"]:
                open(os.path.join(tmp, name), 'w').close()
            result = batch.discover_files(tmp, ('.pdf',))
            self.assertEqual(
                [os.path.basename(f) for f in result],
                ["a.pdf", "b.PDF", "c.pdf"],
            )

    def test_ignores_subdirectories(self):
        with tempfile.TemporaryDirectory() as tmp:
            open(os.path.join(tmp, "a.pdf"), 'w').close()
            os.makedirs(os.path.join(tmp, "subdir"))
            open(os.path.join(tmp, "subdir", "b.pdf"), 'w').close()
            result = batch.discover_files(tmp, ('.pdf',))
            self.assertEqual([os.path.basename(f) for f in result], ["a.pdf"])

    def test_empty_folder_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = batch.discover_files(tmp, ('.pdf',))
            self.assertEqual(result, [])

    def test_multiple_extensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ["a.docx", "b.doc", "c.pdf"]:
                open(os.path.join(tmp, name), 'w').close()
            result = batch.discover_files(tmp, ('.docx', '.doc'))
            self.assertEqual(
                sorted(os.path.basename(f) for f in result),
                ["a.docx", "b.doc"],
            )


class TestRunBatch(unittest.TestCase):

    def test_no_files_returns_empty_message(self):
        result = batch.run_batch([], lambda f: "Successfully processed", empty_message="No matching files found.")
        self.assertEqual(result, "No matching files found.")

    def test_all_succeed(self):
        files = ["a.pdf", "b.pdf"]
        result = batch.run_batch(files, lambda f: f"Successfully processed {f}")
        self.assertIn("Batch complete: 2/2 succeeded.", result)
        self.assertIn("[OK] a.pdf", result)
        self.assertIn("[OK] b.pdf", result)

    def test_continues_after_failure_and_reports_summary(self):
        files = ["a.pdf", "b.pdf", "c.pdf"]

        def process_one(f):
            if f == "b.pdf":
                return "Error: Incorrect password."
            return f"Successfully processed {f}"

        result = batch.run_batch(files, process_one)
        self.assertIn("Batch complete: 2/3 succeeded.", result)
        self.assertIn("[OK] a.pdf", result)
        self.assertIn("[FAIL] b.pdf: Error: Incorrect password.", result)
        self.assertIn("[OK] c.pdf", result)

    def test_continues_after_exception(self):
        files = ["a.pdf", "b.pdf"]

        def process_one(f):
            if f == "a.pdf":
                raise ValueError("boom")
            return f"Successfully processed {f}"

        result = batch.run_batch(files, process_one)
        self.assertIn("Batch complete: 1/2 succeeded.", result)
        self.assertIn("[FAIL] a.pdf: boom", result)
        self.assertIn("[OK] b.pdf", result)


class TestBatchRemovePassword(unittest.TestCase):

    @patch('lib.batch.remove_password')
    def test_calls_remove_password_per_file_with_shared_password(self, mock_remove):
        mock_remove.side_effect = lambda **kwargs: f"Successfully removed password. Saved to {kwargs['input_file']}"
        with tempfile.TemporaryDirectory() as tmp:
            open(os.path.join(tmp, "a.pdf"), 'w').close()
            open(os.path.join(tmp, "b.pdf"), 'w').close()
            result = batch.batch_remove_password(input_folder=tmp, password="secret")

        self.assertEqual(mock_remove.call_count, 2)
        for _, kwargs in mock_remove.call_args_list:
            self.assertEqual(kwargs['password'], "secret")
        self.assertIn("Batch complete: 2/2 succeeded.", result)

    def test_missing_folder_returns_error(self):
        result = batch.batch_remove_password(input_folder="does_not_exist_dir", password="secret")
        self.assertIn("Error", result)

    @patch('lib.batch.remove_password')
    def test_no_pdfs_in_folder(self, mock_remove):
        with tempfile.TemporaryDirectory() as tmp:
            result = batch.batch_remove_password(input_folder=tmp, password="secret")
        mock_remove.assert_not_called()
        self.assertIn("No", result)


class TestBatchCompressPdf(unittest.TestCase):

    @patch('lib.batch.compress_pdf')
    def test_passes_level_to_compress_pdf(self, mock_compress):
        mock_compress.side_effect = lambda **kwargs: f"Successfully compressed {kwargs['input_file']}"
        with tempfile.TemporaryDirectory() as tmp:
            open(os.path.join(tmp, "a.pdf"), 'w').close()
            open(os.path.join(tmp, "b.pdf"), 'w').close()
            result = batch.batch_compress_pdf(input_folder=tmp, level="medium")

        self.assertEqual(mock_compress.call_count, 2)
        for _, kwargs in mock_compress.call_args_list:
            self.assertEqual(kwargs['level'], "medium")
        self.assertIn("Batch complete: 2/2 succeeded.", result)

    @patch('lib.batch.compress_pdf')
    def test_missing_level_prompts_for_level(self, mock_compress):
        with tempfile.TemporaryDirectory() as tmp:
            open(os.path.join(tmp, "a.pdf"), 'w').close()
            result = batch.batch_compress_pdf(input_folder=tmp)
        mock_compress.assert_not_called()
        self.assertIn("low", result)
        self.assertIn("medium", result)
        self.assertIn("high", result)

    @patch('lib.batch.compress_pdf')
    def test_invalid_level_returns_error(self, mock_compress):
        with tempfile.TemporaryDirectory() as tmp:
            result = batch.batch_compress_pdf(input_folder=tmp, level="bogus")
        mock_compress.assert_not_called()
        self.assertIn("Error: Invalid compression level", result)


class TestBatchSplitPdf(unittest.TestCase):

    @patch('lib.batch.split_pdf')
    def test_creates_per_file_subfolder_to_avoid_collisions(self, mock_split):
        mock_split.side_effect = lambda **kwargs: f"Successfully split into {kwargs['output_folder']}"
        with tempfile.TemporaryDirectory() as tmp:
            open(os.path.join(tmp, "report.pdf"), 'w').close()
            batch.batch_split_pdf(input_folder=tmp)

        self.assertEqual(mock_split.call_count, 1)
        _, kwargs = mock_split.call_args
        self.assertTrue(kwargs['output_folder'].endswith("report_pages"))


if __name__ == '__main__':
    unittest.main()
