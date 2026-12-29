import json
import os
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from lib import state


class TestState(unittest.TestCase):

    def test_get_state_path_uses_generic_pdfmagick_filename(self):
        path = state.get_state_path()
        self.assertTrue(path.endswith("pdfmagick_state.json"))

    def test_load_state_returns_empty_dict_when_missing_or_corrupt(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            missing = os.path.join(tmpdir, "missing.json")
            self.assertEqual(state.load_state(missing), {})

            corrupt = os.path.join(tmpdir, "corrupt.json")
            with open(corrupt, "w", encoding="utf-8") as f:
                f.write("{not json")
            self.assertEqual(state.load_state(corrupt), {})

    def test_update_state_preserves_existing_keys(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "pdfmagick_state.json")
            self.assertTrue(state.update_state("other_setting", {"a": 1}, path))
            self.assertTrue(state.update_state("model_cooldowns", {"m": {"until": 99}}, path))

            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.assertEqual(data["other_setting"], {"a": 1})
            self.assertEqual(data["model_cooldowns"], {"m": {"until": 99}})

    @patch("lib.state.open", side_effect=OSError("read-only filesystem"))
    def test_update_state_returns_false_on_write_error(self, mock_open):
        self.assertFalse(state.update_state("k", "v", path="readonly/pdfmagick_state.json"))


if __name__ == "__main__":
    unittest.main()
