import os
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image
from pypdf import PdfReader, PdfWriter

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lib import compress


def _make_noisy_image_pdf(path, size=(1600, 1200), quality=95):
    im = Image.effect_noise(size, 60).convert("RGB")
    im.save(path, "PDF", quality=quality)


def _make_text_only_pdf(path):
    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    with open(path, "wb") as f:
        writer.write(f)


class TestCompressionLevelHelpers(unittest.TestCase):

    def test_normalize_compression_level(self):
        self.assertEqual(compress.normalize_compression_level("low"), "low")
        self.assertEqual(compress.normalize_compression_level("  HIGH "), "high")
        self.assertEqual(compress.normalize_compression_level("2"), "medium")
        self.assertEqual(compress.normalize_compression_level("1"), "low")
        self.assertEqual(compress.normalize_compression_level("3"), "high")
        self.assertIsNone(compress.normalize_compression_level("ultra"))
        self.assertIsNone(compress.normalize_compression_level(None))

    def test_prompt_compression_level_retries_until_valid(self):
        with patch("builtins.input", side_effect=["invalid", "3"]):
            level = compress.prompt_compression_level()
        self.assertEqual(level, "high")


class TestCompressPdf(unittest.TestCase):

    def test_missing_file_returns_error(self):
        result = compress.compress_pdf("does_not_exist.pdf", level="low")
        self.assertIn("Error", result)

    def test_invalid_level_returns_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "doc.pdf")
            _make_text_only_pdf(src)
            result = compress.compress_pdf(src, level="extreme")
            self.assertIn("Error: Invalid compression level", result)

    def test_prompts_user_when_level_not_specified(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "doc.pdf")
            _make_text_only_pdf(src)
            with patch("builtins.input", return_value="medium") as mock_input:
                result = compress.compress_pdf(src, output_folder=tmp)
            mock_input.assert_called_once()
            self.assertIn("Successfully compressed PDF (medium)", result)

    def test_levels_produce_progressively_smaller_image_pdfs(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "noisy.pdf")
            _make_noisy_image_pdf(src, size=(2000, 1500), quality=95)

            sizes = {}
            for level in ("low", "medium", "high"):
                out_name = f"out_{level}.pdf"
                result = compress.compress_pdf(
                    src,
                    output_folder=tmp,
                    output_filename=out_name,
                    level=level,
                )
                self.assertTrue(result.startswith(f"Successfully compressed PDF ({level})"))
                out_path = os.path.join(tmp, out_name)
                self.assertTrue(os.path.isfile(out_path))
                # Ensure output PDF is still valid and readable
                reader = PdfReader(out_path)
                self.assertEqual(len(reader.pages), 1)
                self.assertEqual(len(reader.pages[0].images), 1)
                sizes[level] = os.path.getsize(out_path)

            orig_size = os.path.getsize(src)
            self.assertLessEqual(sizes["low"], orig_size)
            self.assertLess(sizes["medium"], sizes["low"])
            self.assertLess(sizes["high"], sizes["medium"])

    def test_low_level_is_lossless_for_image_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "noisy.pdf")
            _make_noisy_image_pdf(src, size=(2000, 1500), quality=90)
            out_name = "out_low.pdf"
            compress.compress_pdf(src, output_folder=tmp, output_filename=out_name, level="low")

            reader = PdfReader(os.path.join(tmp, out_name))
            img = reader.pages[0].images[0].image
            self.assertEqual(img.size, (2000, 1500))

    def test_high_level_downsamples_large_images(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = os.path.join(tmp, "big.pdf")
            _make_noisy_image_pdf(src, size=(2400, 1600), quality=90)
            out_name = "out_high.pdf"
            compress.compress_pdf(src, output_folder=tmp, output_filename=out_name, level="high")

            reader = PdfReader(os.path.join(tmp, out_name))
            img = reader.pages[0].images[0].image
            self.assertLessEqual(max(img.size), compress.COMPRESSION_LEVELS["high"]["max_image_dim"])


if __name__ == '__main__':
    unittest.main()
