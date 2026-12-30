import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime
from unittest.mock import patch
from zoneinfo import ZoneInfo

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
        downloads = os.path.join(os.path.expanduser("~"), "Downloads")
        
        # Case 1: No range string -> split_mode '1', default output
        agent.tool_split_pdf(input_file='test.pdf')
        mock_split.assert_called_with(input_file='test.pdf', output_folder=downloads, split_mode='1', range_string=None)
        
        # Case 2: Range string -> split_mode '2', default output
        agent.tool_split_pdf(input_file='test.pdf', range_string='1-3')
        mock_split.assert_called_with(input_file='test.pdf', output_folder=downloads, split_mode='2', range_string='1-3')

    @patch('lib.agent.os.path.isdir', return_value=False)
    def test_tool_merge_all_folder_not_found(self, mock_isdir):
        result = agent.tool_merge_all_files_in_folder(input_folder='non_existent')
        self.assertIn("Error: The folder 'non_existent' does not exist", result)

    @patch('lib.agent.os.path.isdir', return_value=True)
    @patch('lib.agent.merge_pdfs')
    def test_tool_merge_all_valid(self, mock_merge, mock_isdir):
        downloads = os.path.join(os.path.expanduser("~"), "Downloads")
        agent.tool_merge_all_files_in_folder(input_folder='folder', output_filename='out.pdf')
        mock_merge.assert_called_with(input_folder='folder', output_path=downloads, output_filename='out.pdf')

    @patch('lib.agent.merge_specific_files')
    def test_tool_merge_specific(self, mock_merge):
        # merge_specific_files defaults internally, so wrapper passes what it gets (if arguments matched wrapper args)
        # Wait, wrapper passes args to merge_specific_files. wrapper signature: (file_paths, output_filename).
        # Wrapper calls merge_specific_files(file_paths, output_filename).
        # Library function signature: (file_paths, output_folder=None, output_filename="merged.pdf")
        # So wrapper calls it with output_folder implied as None (default in lib func).
        # Actually wrapper doesn't pass output_folder.
        # So this test remains same?
        # Let's check lib/agent.py again for tool_merge_specific_files.
        # It calls: return merge_specific_files(file_paths=file_paths, output_filename=output_filename)
        # So output_folder is NOT passed, relying on lib default (which is Downloads, no prompt).
        # So test is fine.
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
        downloads = os.path.join(os.path.expanduser("~"), "Downloads")
        # Wrapper now defaults output_folder and output_filename
        agent.tool_remove_password(input_file='test.pdf', password='pass')
        # Expect default filename "unlocked_test.pdf"
        mock_remove.assert_called_with(input_file='test.pdf', password='pass', output_folder=downloads, output_filename='unlocked_test.pdf')

    @patch('lib.agent.os.path.isfile', return_value=False)
    def test_tool_rotate_pdf_file_not_found(self, mock_isfile):
        result = agent.tool_rotate_pdf(input_file='non_existent.pdf', degrees=90)
        self.assertIn("Error: The file 'non_existent.pdf' was not found", result)

    @patch('lib.agent.os.path.isfile', return_value=True)
    @patch('lib.agent.rotate_pdf')
    def test_tool_rotate_pdf_valid(self, mock_rotate, mock_isfile):
        input_dir = os.path.dirname('test.pdf') # ''
        # Case 1: No range -> page_choice '1', default output folder (dirname of input)
        agent.tool_rotate_pdf(input_file='test.pdf', degrees=90)
        mock_rotate.assert_called_with(input_file='test.pdf', output_folder=input_dir, degrees=90, page_choice='1', page_range_input=None)

        # Case 2: Range -> page_choice '2'
        agent.tool_rotate_pdf(input_file='test.pdf', degrees=90, page_range_input='1-3')
        mock_rotate.assert_called_with(input_file='test.pdf', output_folder=input_dir, degrees=90, page_choice='2', page_range_input='1-3')


class TestAgentBatchWrappers(unittest.TestCase):

    @patch('lib.agent.os.path.isdir', return_value=False)
    def test_tool_batch_remove_password_folder_not_found(self, mock_isdir):
        result = agent.tool_batch_remove_password(input_folder='missing', password='pass')
        self.assertIn("Error: The folder 'missing' does not exist", result)

    @patch('lib.agent.os.path.isdir', return_value=True)
    @patch('lib.agent.batch_remove_password')
    def test_tool_batch_remove_password_valid(self, mock_batch, mock_isdir):
        agent.tool_batch_remove_password(input_folder='folder', password='pass')
        mock_batch.assert_called_with(input_folder='folder', password='pass', output_folder=None)

    @patch('lib.agent.os.path.isdir', return_value=False)
    def test_tool_batch_add_password_folder_not_found(self, mock_isdir):
        result = agent.tool_batch_add_password(input_folder='missing', password='pass')
        self.assertIn("Error: The folder 'missing' does not exist", result)

    @patch('lib.agent.os.path.isdir', return_value=True)
    @patch('lib.agent.batch_add_password')
    def test_tool_batch_add_password_valid(self, mock_batch, mock_isdir):
        agent.tool_batch_add_password(input_folder='folder', password='pass')
        mock_batch.assert_called_with(input_folder='folder', password='pass', output_folder=None)

    @patch('lib.agent.os.path.isdir', return_value=True)
    @patch('lib.agent.batch_rotate_pdf')
    def test_tool_batch_rotate_pdf_valid(self, mock_batch, mock_isdir):
        agent.tool_batch_rotate_pdf(input_folder='folder', degrees=90)
        mock_batch.assert_called_with(input_folder='folder', degrees=90, output_folder=None, page_range_input=None)

    @patch('lib.agent.os.path.isfile', return_value=True)
    @patch('lib.agent.compress_pdf')
    def test_tool_compress_pdf_valid(self, mock_compress, mock_isfile):
        agent.tool_compress_pdf(input_file='test.pdf', level='medium')
        mock_compress.assert_called_with(input_file='test.pdf', level='medium')

    @patch('lib.agent.os.path.isfile', return_value=True)
    @patch('lib.agent.compress_pdf')
    def test_tool_compress_pdf_without_level_asks_followup(self, mock_compress, mock_isfile):
        result = agent.tool_compress_pdf(input_file='test.pdf')
        mock_compress.assert_not_called()
        self.assertIn("low", result)
        self.assertIn("medium", result)
        self.assertIn("high", result)

    @patch('lib.agent.os.path.isfile', return_value=True)
    @patch('lib.agent.compress_pdf')
    def test_tool_compress_pdf_invalid_level_asks_followup(self, mock_compress, mock_isfile):
        result = agent.tool_compress_pdf(input_file='test.pdf', level='ultra')
        mock_compress.assert_not_called()
        self.assertIn("Invalid compression level", result)
        self.assertIn("low", result)

    @patch('lib.agent.os.path.isdir', return_value=True)
    @patch('lib.agent.batch_compress_pdf')
    def test_tool_batch_compress_pdf_valid(self, mock_batch, mock_isdir):
        agent.tool_batch_compress_pdf(input_folder='folder', level='high')
        mock_batch.assert_called_with(input_folder='folder', output_folder=None, level='high')

    @patch('lib.agent.os.path.isdir', return_value=True)
    @patch('lib.agent.batch_compress_pdf')
    def test_tool_batch_compress_pdf_without_level_asks_followup(self, mock_batch, mock_isdir):
        result = agent.tool_batch_compress_pdf(input_folder='folder')
        mock_batch.assert_not_called()
        self.assertIn("low", result)
        self.assertIn("medium", result)
        self.assertIn("high", result)

    @patch('lib.agent.os.path.isdir', return_value=True)
    @patch('lib.agent.batch_convert_docx_to_pdf')
    def test_tool_batch_convert_docx_to_pdf_valid(self, mock_batch, mock_isdir):
        agent.tool_batch_convert_docx_to_pdf(input_folder='folder')
        mock_batch.assert_called_with(input_folder='folder', output_folder=None)

    @patch('lib.agent.os.path.isdir', return_value=True)
    @patch('lib.agent.batch_split_pdf')
    def test_tool_batch_split_pdf_valid(self, mock_batch, mock_isdir):
        agent.tool_batch_split_pdf(input_folder='folder', range_string='1-3')
        mock_batch.assert_called_with(input_folder='folder', output_folder=None, range_string='1-3')


class FakeMessage:
    def __init__(self, content):
        self.content = content


class FakeModel:
    def __init__(self, name, supported_actions=None):
        self.name = f"models/{name}"
        self.supported_actions = supported_actions


class FakeRpcError(Exception):
    def __init__(self, message, code=None, details=None):
        super().__init__(message)
        self.code = code
        self.details = details


class TestGetAvailableModel(unittest.TestCase):

    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self._state_path = os.path.join(self._tmpdir.name, "pdfmagick_state.json")
        self._state_patcher = patch("lib.state.get_state_path", return_value=self._state_path)
        self._state_patcher.start()
        agent._cached_model = None
        agent._cached_candidates = None
        agent._cached_api_key = None
        agent._cooldowns = None

    def tearDown(self):
        self._state_patcher.stop()
        self._tmpdir.cleanup()
        agent._cached_model = None
        agent._cached_candidates = None
        agent._cached_api_key = None
        agent._cooldowns = None

    @patch.dict(os.environ, {'GEMINI_MODEL': '  gemini-4-hydrogen  '})
    @patch('lib.agent.genai.Client')
    def test_env_var_override_skips_api_lookup(self, mock_client_cls):
        self.assertEqual(agent.get_available_model("fake-key"), "gemini-4-hydrogen")
        mock_client_cls.assert_not_called()

    @patch('lib.agent.genai.Client')
    def test_caches_selected_model_per_session(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        mock_client.models.list.return_value = [
            FakeModel("gemini-4-helium", ["generateContent"]),
        ]
        self.assertEqual(agent.get_available_model("key-1"), "gemini-4-helium")
        self.assertEqual(agent.get_available_model("key-1"), "gemini-4-helium")
        self.assertEqual(mock_client.models.list.call_count, 1)

        # Changing the API key refreshes the cache
        mock_client.models.list.return_value = [
            FakeModel("gemini-3.8-flash", ["generateContent"]),
        ]
        self.assertEqual(agent.get_available_model("key-2"), "gemini-3.8-flash")
        self.assertEqual(mock_client.models.list.call_count, 2)

    @patch('lib.agent.genai.Client')
    def test_does_not_cache_failed_lookup(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        mock_client.models.list.side_effect = RuntimeError("transient error")
        self.assertEqual(agent.get_available_model("key-1"), agent.DEFAULT_MODEL)
        self.assertIsNone(agent._cached_model)

    @patch('lib.agent.genai.Client')
    def test_prefers_gemini_4_helium_over_flash_models(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        mock_client.models.list.return_value = [
            FakeModel("gemini-2.5-flash-lite", ["generateContent"]),
            FakeModel("gemini-3.8-flash", ["generateContent"]),
            FakeModel("gemini-flash-latest", ["generateContent"]),
            FakeModel("gemini-4-hydrogen", ["generateContent"]),
            FakeModel("gemini-4-helium", ["generateContent"]),
            FakeModel("gemini-4-carbon", ["generateContent"]),
        ]
        self.assertEqual(agent.get_available_model("fake-key"), "gemini-4-helium")

    @patch('lib.agent.genai.Client')
    def test_prefers_hydrogen_over_flash_and_paid_only_models(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        mock_client.models.list.return_value = [
            FakeModel("gemini-4-carbon", ["generateContent"]),
            FakeModel("gemini-4-neon", ["generateContent"]),
            FakeModel("gemini-flash-latest", ["generateContent"]),
            FakeModel("gemini-3.8-flash", ["generateContent"]),
            FakeModel("gemini-4-hydrogen", ["generateContent"]),
        ]
        self.assertEqual(agent.get_available_model("fake-key"), "gemini-4-hydrogen")

    @patch('lib.agent.genai.Client')
    def test_prefers_latest_flash_alias_when_gemini_4_absent(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        mock_client.models.list.return_value = [
            FakeModel("gemini-2.5-flash-lite", ["generateContent"]),
            FakeModel("gemini-3.8-flash", ["generateContent"]),
            FakeModel("gemini-flash-latest", ["generateContent"]),
        ]
        self.assertEqual(agent.get_available_model("fake-key"), "gemini-flash-latest")

    @patch('lib.agent.genai.Client')
    def test_picks_newest_explicit_model_when_aliases_absent(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        mock_client.models.list.return_value = [
            FakeModel("gemini-2.5-flash-lite", ["generateContent"]),
            FakeModel("gemini-3.5-flash-lite", ["generateContent"]),
            FakeModel("gemini-3.8-flash", ["generateContent"]),
        ]
        self.assertEqual(agent.get_available_model("fake-key"), "gemini-3.8-flash")

    @patch('lib.agent.genai.Client')
    def test_dynamic_fallback_filters_specialized_models_and_ranks_by_capability(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        mock_client.models.list.return_value = [
            FakeModel("gemini-9.0-flash-tts", ["generateContent"]),
            FakeModel("gemini-9.0-flash-image", ["generateContent"]),
            FakeModel("gemini-9.0-live", ["bidiGenerateContent"]),
            FakeModel("gemini-9.0-embedding", ["embedContent"]),
            FakeModel("gemini-5.0-flash-preview", ["generateContent"]),
            FakeModel("gemini-4.9-flash", ["generateContent"]),
            FakeModel("gemini-5.0-flash-lite", ["generateContent"]),
            FakeModel("gemini-5.0-flash", ["generateContent"]),
            FakeModel("gemini-5.0-pro", ["generateContent"]),
            FakeModel("gemini-5.0-hydrogen", ["generateContent"]),
            FakeModel("gemini-5.0-helium", ["generateContent"]),
        ]
        self.assertEqual(agent.get_available_model("fake-key"), "gemini-5.0-helium")

    @patch('lib.agent.genai.Client')
    def test_ignores_model_without_generate_content_action(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        mock_client.models.list.return_value = [
            FakeModel("gemini-flash-latest", ["embedContent"]),
            FakeModel("gemini-3.6-flash", ["generateContent"]),
        ]
        self.assertEqual(agent.get_available_model("fake-key"), "gemini-3.6-flash")

    @patch('lib.agent.genai.Client')
    def test_defaults_to_default_model_when_listing_fails(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        mock_client.models.list.side_effect = RuntimeError("network down")
        self.assertEqual(agent.get_available_model("fake-key"), agent.DEFAULT_MODEL)


class TestCooldownClassificationAndFallback(unittest.TestCase):

    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self._state_path = os.path.join(self._tmpdir.name, "pdfmagick_state.json")
        self._state_patcher = patch("lib.state.get_state_path", return_value=self._state_path)
        self._state_patcher.start()
        agent._cached_model = None
        agent._cached_candidates = None
        agent._cached_api_key = None
        agent._cooldowns = None

    def tearDown(self):
        self._state_patcher.stop()
        self._tmpdir.cleanup()
        agent._cached_model = None
        agent._cached_candidates = None
        agent._cached_api_key = None
        agent._cooldowns = None

    def test_zero_quota_sets_24h_cooldown(self):
        now = 1_700_000_000.0
        exc = FakeRpcError(
            "429 RESOURCE_EXHAUSTED",
            code=429,
            details={
                "error": {
                    "details": [
                        {
                            "@type": "type.googleapis.com/google.rpc.ErrorInfo",
                            "metadata": {
                                "quota_limit_value": "0",
                                "quota_limit": "GenerateContentRequestsPerDayPerProject",
                                "quota_metric": "generativelanguage.googleapis.com/generate_content_free_tier_requests",
                            },
                        }
                    ]
                }
            },
        )
        until_ts, reason, metric = agent._classify_retryable_error(exc, now=now)
        self.assertEqual(until_ts, now + 24 * 3600)
        self.assertIn("zero quota", reason)
        self.assertIn("free_tier_requests", metric)

    def test_per_day_quota_resets_at_pacific_midnight(self):
        pacific = ZoneInfo("America/Los_Angeles")
        now_dt = datetime(2026, 6, 15, 14, 30, 0, tzinfo=pacific)
        now = now_dt.timestamp()
        exc = FakeRpcError(
            "429 RESOURCE_EXHAUSTED",
            code=429,
            details={
                "error": {
                    "details": [
                        {
                            "@type": "type.googleapis.com/google.rpc.QuotaFailure",
                            "violations": [
                                {
                                    "quotaMetric": "generativelanguage.googleapis.com/generate_content_free_tier_requests",
                                    "quotaId": "GenerateRequestsPerDayPerProjectPerModel-FreeTier",
                                    "quotaValue": "20",
                                }
                            ],
                        }
                    ]
                }
            },
        )
        until_ts, reason, _ = agent._classify_retryable_error(exc, now=now)
        expected = datetime(2026, 6, 16, 0, 0, 0, tzinfo=pacific).timestamp() + agent.DAILY_RESET_BUFFER_SECONDS
        self.assertEqual(until_ts, expected)
        self.assertIn("PerDay", reason)

    def test_per_minute_quota_uses_retry_delay_or_60s(self):
        now = 1_700_000_000.0
        exc_short = FakeRpcError(
            "429 RESOURCE_EXHAUSTED",
            code=429,
            details={
                "error": {
                    "details": [
                        {
                            "@type": "type.googleapis.com/google.rpc.ErrorInfo",
                            "metadata": {"quota_limit": "RequestsPerMinute", "quota_limit_value": "15"},
                        },
                        {
                            "@type": "type.googleapis.com/google.rpc.RetryInfo",
                            "retryDelay": "12s",
                        },
                    ]
                }
            },
        )
        until_short, reason_short, _ = agent._classify_retryable_error(exc_short, now=now)
        self.assertEqual(until_short, now + 60.0)
        self.assertIn("PerMinute", reason_short)

        exc_long = FakeRpcError(
            "429 RESOURCE_EXHAUSTED",
            code=429,
            details={
                "error": {
                    "details": [
                        {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "95s"}
                    ]
                }
            },
        )
        until_long, _, _ = agent._classify_retryable_error(exc_long, now=now)
        self.assertEqual(until_long, now + 95.0)

    def test_503_unavailable_sets_30s_cooldown(self):
        now = 1_700_000_000.0
        exc = FakeRpcError("503 UNAVAILABLE: model is overloaded", code=503)
        until_ts, reason, _ = agent._classify_retryable_error(exc, now=now)
        self.assertEqual(until_ts, now + 30.0)
        self.assertIn("503", reason)

    def test_non_retryable_400_returns_none(self):
        exc = FakeRpcError("400 INVALID_ARGUMENT: malformed prompt", code=400)
        self.assertIsNone(agent._classify_retryable_error(exc))

    def test_cooldowns_persist_across_cache_reset(self):
        future = 9_999_999_999.0
        agent._mark_model_unavailable("gemini-4-carbon", future, "zero quota (quota_limit_value=0)")
        # Simulate CLI restart by clearing in-memory cache
        agent._cooldowns = None
        self.assertFalse(agent._is_model_available("gemini-4-carbon"))

    @patch.dict(os.environ, {'GOOGLE_API_KEY': 'fake-key', 'GEMINI_MODEL': 'gemini-4-carbon'})
    @patch('lib.agent.create_agent')
    @patch('lib.agent.ChatGoogleGenerativeAI')
    def test_override_in_cooldown_falls_back_with_notice(self, mock_llm, mock_create_agent):
        agent._cached_candidates = ["gemini-4-helium", "gemini-4-hydrogen"]
        agent._cached_api_key = "fake-key"
        agent._mark_model_unavailable("gemini-4-carbon", 9_999_999_999.0, "zero quota (quota_limit_value=0)")

        buf = io.StringIO()
        with redirect_stdout(buf):
            selected = agent.get_available_model("fake-key")
        self.assertEqual(selected, "gemini-4-helium")
        self.assertIn("Model override 'gemini-4-carbon' is unavailable", buf.getvalue())
        self.assertIn("gemini-4-helium", buf.getvalue())


class TestProcessCommand(unittest.TestCase):

    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self._state_path = os.path.join(self._tmpdir.name, "pdfmagick_state.json")
        self._state_patcher = patch("lib.state.get_state_path", return_value=self._state_path)
        self._state_patcher.start()
        agent._cached_model = None
        agent._cached_candidates = None
        agent._cached_api_key = None
        agent._cooldowns = None

    def tearDown(self):
        self._state_patcher.stop()
        self._tmpdir.cleanup()
        agent._cached_model = None
        agent._cached_candidates = None
        agent._cached_api_key = None
        agent._cooldowns = None

    @patch.dict(os.environ, {'GOOGLE_API_KEY': 'fake-key'})
    @patch('lib.agent.create_agent')
    @patch('lib.agent.ChatGoogleGenerativeAI')
    @patch('lib.agent.get_available_model', return_value='gemini-2.5-flash')
    def test_process_command_forwards_history(self, mock_model, mock_llm, mock_create_agent):
        mock_agent = mock_create_agent.return_value
        mock_agent.invoke.return_value = {"messages": [FakeMessage("Done!")]}
        history = [("human", "compress report.pdf"), ("ai", "Which level?")]
        result = agent.process_command("high", history=history)
        self.assertEqual(result, "Done!")
        passed_messages = mock_agent.invoke.call_args[0][0]["messages"]
        self.assertEqual(passed_messages, history + [("human", "high")])
        # Ensure caller's history list was not mutated
        self.assertEqual(len(history), 2)

    @patch.dict(os.environ, {'GOOGLE_API_KEY': 'fake-key'})
    @patch('lib.agent.create_agent')
    @patch('lib.agent.ChatGoogleGenerativeAI')
    @patch('lib.agent.get_available_model', return_value='gemini-4-helium')
    def test_extracts_text_from_list_content_blocks(self, mock_model, mock_llm, mock_create_agent):
        mock_agent = mock_create_agent.return_value
        mock_agent.invoke.return_value = {
            "messages": [
                FakeMessage([
                    {"type": "text", "text": "Which compression level?", "extras": {"signature": "abc123"}}
                ])
            ]
        }
        result = agent.process_command("compress test.pdf")
        self.assertIsInstance(result, str)
        self.assertEqual(result, "Which compression level?")

    @patch.dict(os.environ, {'GOOGLE_API_KEY': 'fake-key'})
    @patch('lib.agent.create_agent')
    @patch('lib.agent.ChatGoogleGenerativeAI')
    @patch('lib.agent.get_available_model', return_value='gemini-4-helium')
    def test_skips_non_text_list_content_blocks(self, mock_model, mock_llm, mock_create_agent):
        mock_agent = mock_create_agent.return_value
        mock_agent.invoke.return_value = {
            "messages": [
                FakeMessage("Tool succeeded."),
                FakeMessage([{"type": "thinking", "thinking": "hmm"}]),
            ]
        }
        result = agent.process_command("do something")
        self.assertEqual(result, "Tool succeeded.")

    @patch.dict(os.environ, {'GOOGLE_API_KEY': 'fake-key'})
    @patch('lib.agent.create_agent')
    @patch('lib.agent.ChatGoogleGenerativeAI')
    @patch('lib.agent.get_available_model', return_value='gemini-2.5-flash')
    def test_returns_final_message_when_non_empty(self, mock_model, mock_llm, mock_create_agent):
        mock_agent = mock_create_agent.return_value
        mock_agent.invoke.return_value = {"messages": [FakeMessage("Done!")]}
        result = agent.process_command("do something")
        self.assertEqual(result, "Done!")

    @patch.dict(os.environ, {'GOOGLE_API_KEY': 'fake-key'})
    @patch('lib.agent.create_agent')
    @patch('lib.agent.ChatGoogleGenerativeAI')
    @patch('lib.agent.get_available_model', return_value='gemini-2.5-flash')
    def test_falls_back_to_tool_result_when_final_message_empty(self, mock_model, mock_llm, mock_create_agent):
        mock_agent = mock_create_agent.return_value
        mock_agent.invoke.return_value = {
            "messages": [
                FakeMessage("go remove the password"),
                FakeMessage(""),  # tool-call AIMessage, no text
                FakeMessage("Batch complete: 4/4 succeeded."),  # ToolMessage result
                FakeMessage(""),  # empty final AIMessage after the tool call
            ]
        }
        result = agent.process_command("remove password from all files")
        self.assertEqual(result, "Batch complete: 4/4 succeeded.")

    @patch.dict(os.environ, {'GOOGLE_API_KEY': 'fake-key'})
    @patch('lib.agent.create_agent')
    @patch('lib.agent.ChatGoogleGenerativeAI')
    @patch('lib.agent.get_available_model', return_value='gemini-2.5-flash')
    def test_all_messages_empty_returns_fallback_text(self, mock_model, mock_llm, mock_create_agent):
        mock_agent = mock_create_agent.return_value
        mock_agent.invoke.return_value = {"messages": [FakeMessage(""), FakeMessage("")]}
        result = agent.process_command("do something")
        self.assertEqual(result, "The request completed, but no response was generated.")

    @patch.dict(os.environ, {'GOOGLE_API_KEY': 'fake-key'})
    @patch('lib.agent.create_agent')
    @patch('lib.agent.ChatGoogleGenerativeAI')
    def test_falls_back_to_next_model_on_quota_error_and_records_cooldown(self, mock_llm, mock_create_agent):
        agent._cached_candidates = ["gemini-4-helium", "gemini-4-hydrogen", "gemini-3.8-flash"]
        agent._cached_api_key = "fake-key"

        mock_agent = mock_create_agent.return_value
        mock_agent.invoke.side_effect = [
            FakeRpcError("429 RESOURCE_EXHAUSTED: RequestsPerMinute exceeded", code=429),
            {"messages": [FakeMessage("Succeeded with hydrogen!")]},
        ]

        result = agent.process_command("split test.pdf")
        self.assertEqual(result, "Succeeded with hydrogen!")
        self.assertEqual(mock_llm.call_count, 2)
        self.assertEqual(mock_llm.call_args_list[0].kwargs["model"], "gemini-4-helium")
        self.assertEqual(mock_llm.call_args_list[1].kwargs["model"], "gemini-4-hydrogen")
        self.assertFalse(agent._is_model_available("gemini-4-helium"))
        # Next call picks hydrogen while helium is in cooldown
        self.assertEqual(agent.get_available_model("fake-key"), "gemini-4-hydrogen")
        # Once cooldown expires, helium is automatically preferred again
        agent._cooldowns["gemini-4-helium"]["until"] = 0
        self.assertEqual(agent.get_available_model("fake-key"), "gemini-4-helium")

    @patch.dict(os.environ, {'GOOGLE_API_KEY': 'fake-key'})
    @patch('lib.agent.create_agent')
    @patch('lib.agent.ChatGoogleGenerativeAI')
    def test_does_not_fall_back_on_non_retryable_400_error(self, mock_llm, mock_create_agent):
        agent._cached_candidates = ["gemini-4-helium", "gemini-4-hydrogen"]
        agent._cached_api_key = "fake-key"

        mock_agent = mock_create_agent.return_value
        mock_agent.invoke.side_effect = FakeRpcError("400 INVALID_ARGUMENT: bad prompt", code=400)

        result = agent.process_command("split test.pdf")
        self.assertEqual(result, "AI Error: 400 INVALID_ARGUMENT: bad prompt")
        self.assertEqual(mock_llm.call_count, 1)
        self.assertTrue(agent._is_model_available("gemini-4-helium"))

    @patch.dict(os.environ, {'GOOGLE_API_KEY': 'fake-key', 'GEMINI_MODEL': 'gemini-4-carbon'})
    @patch('lib.agent.create_agent')
    @patch('lib.agent.ChatGoogleGenerativeAI')
    def test_override_falls_back_on_runtime_error_with_notice(self, mock_llm, mock_create_agent):
        agent._cached_candidates = ["gemini-4-helium", "gemini-4-hydrogen"]
        agent._cached_api_key = "fake-key"

        mock_agent = mock_create_agent.return_value
        mock_agent.invoke.side_effect = [
            FakeRpcError("429 billing is not enabled for this project", code=429),
            {"messages": [FakeMessage("Done with helium!")]},
        ]

        buf = io.StringIO()
        with redirect_stdout(buf):
            result = agent.process_command("split test.pdf")
        self.assertEqual(result, "Done with helium!")
        self.assertIn("Model override 'gemini-4-carbon' unavailable", buf.getvalue())
        self.assertIn("gemini-4-helium", buf.getvalue())

    @patch.dict(os.environ, {'GOOGLE_API_KEY': 'fake-key'})
    @patch('lib.agent.create_agent')
    @patch('lib.agent.ChatGoogleGenerativeAI')
    def test_reports_all_models_exhausted_with_earliest_timestamp(self, mock_llm, mock_create_agent):
        agent._cached_candidates = ["gemini-4-helium", "gemini-4-hydrogen"]
        agent._cached_api_key = "fake-key"

        mock_agent = mock_create_agent.return_value
        mock_agent.invoke.side_effect = FakeRpcError("429 quota exceeded", code=429)

        result = agent.process_command("split test.pdf")
        self.assertIn("All available Gemini models are currently in cooldown", result)
        self.assertIn("Earliest retry:", result)
        self.assertEqual(mock_llm.call_count, 2)

        # Subsequent call immediately reports cooldown without hitting the API
        mock_llm.reset_mock()
        result2 = agent.process_command("split test.pdf")
        self.assertIn("All available Gemini models are currently in cooldown", result2)
        self.assertEqual(mock_llm.call_count, 0)


if __name__ == '__main__':
    unittest.main()
