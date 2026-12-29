import os
import logging
import pytest
from unittest.mock import patch
import lib.logger as logger_module


def setup_function():
    logger_module._log_file = None
    logger_module._active = False


def test_init_creates_pdfmagick_dir(tmp_path):
    with patch("lib.logger.os.path.expanduser", return_value=str(tmp_path)):
        logger_module.init_session("menu")
    assert (tmp_path / ".pdfmagick").is_dir()
    logger_module.close()


def test_init_creates_log_file_with_correct_name_pattern(tmp_path):
    with patch("lib.logger.os.path.expanduser", return_value=str(tmp_path)):
        logger_module.init_session("AI")
    files = list((tmp_path / ".pdfmagick").glob("pdfmagick-*.log"))
    assert len(files) == 1
    assert files[0].name.startswith("pdfmagick-")
    logger_module.close()


def test_init_writes_session_start_with_mode(tmp_path):
    with patch("lib.logger.os.path.expanduser", return_value=str(tmp_path)):
        logger_module.init_session("AI")
    logger_module.close()
    log_file = list((tmp_path / ".pdfmagick").glob("pdfmagick-*.log"))[0]
    content = log_file.read_text()
    assert "SESSION START" in content
    assert "mode: AI" in content


def test_log_writes_timestamped_line(tmp_path):
    with patch("lib.logger.os.path.expanduser", return_value=str(tmp_path)):
        logger_module.init_session("menu")
    logger_module.log("INPUT", "split report.pdf")
    logger_module.close()
    log_file = list((tmp_path / ".pdfmagick").glob("pdfmagick-*.log"))[0]
    content = log_file.read_text()
    assert "INPUT: split report.pdf" in content


def test_log_line_format_has_timestamp(tmp_path):
    with patch("lib.logger.os.path.expanduser", return_value=str(tmp_path)):
        logger_module.init_session("menu")
    logger_module.log("OPERATION", "split_pdf → test.pdf")
    logger_module.close()
    log_file = list((tmp_path / ".pdfmagick").glob("pdfmagick-*.log"))[0]
    lines = log_file.read_text().splitlines()
    op_line = next(l for l in lines if "OPERATION" in l)
    assert op_line.startswith("[20")  # starts with a year


def test_log_before_init_is_silent():
    logger_module.log("INPUT", "should not crash")  # must not raise


def test_close_writes_session_end(tmp_path):
    with patch("lib.logger.os.path.expanduser", return_value=str(tmp_path)):
        logger_module.init_session("menu")
    logger_module.close()
    log_file = list((tmp_path / ".pdfmagick").glob("pdfmagick-*.log"))[0]
    content = log_file.read_text()
    assert "SESSION END" in content


def test_log_after_close_is_silent(tmp_path):
    with patch("lib.logger.os.path.expanduser", return_value=str(tmp_path)):
        logger_module.init_session("menu")
    logger_module.close()
    logger_module.log("INPUT", "after close")  # must not raise or write


def test_init_survives_permission_error(capsys):
    with patch("lib.logger.os.makedirs", side_effect=PermissionError("denied")):
        logger_module.init_session("menu")  # must not raise
    captured = capsys.readouterr()
    assert "Warning" in captured.out
    # log() calls must be silent no-ops after failed init
    logger_module.log("INPUT", "something")  # must not raise


def test_log_with_no_message_omits_colon(tmp_path):
    with patch("lib.logger.os.path.expanduser", return_value=str(tmp_path)):
        logger_module.init_session("menu")
    logger_module.log("SESSION END")
    logger_module.close()
    log_file = list((tmp_path / ".pdfmagick").glob("pdfmagick-*.log"))[0]
    lines = log_file.read_text().splitlines()
    session_end_line = next(l for l in lines if "SESSION END" in l)
    assert not session_end_line.endswith(":")
    assert ": " not in session_end_line.split("] ", 1)[1]


@pytest.fixture
def restore_root_logger():
    root = logging.getLogger()
    saved_handlers = root.handlers[:]
    saved_level = root.level
    yield
    root.handlers = saved_handlers
    root.setLevel(saved_level)


def test_configure_library_logging_prefixes_with_top_level_package(capsys, restore_root_logger):
    logger_module.configure_library_logging()
    logging.getLogger('PyPDF2.generic._data_structures').warning(
        "Multiple definitions in dictionary at byte 0xc4 for key /AcroForm"
    )
    captured = capsys.readouterr()
    assert captured.err.strip() == "[PyPDF2] Multiple definitions in dictionary at byte 0xc4 for key /AcroForm"


def test_configure_library_logging_applies_to_any_library(capsys, restore_root_logger):
    logger_module.configure_library_logging()
    logging.getLogger('PIL.Image').warning("some pillow warning")
    captured = capsys.readouterr()
    assert captured.err.strip() == "[PIL] some pillow warning"


def test_configure_library_logging_below_threshold_is_silent(capsys, restore_root_logger):
    logger_module.configure_library_logging()
    logging.getLogger('SomeLib.module').info("routine info, not interesting")
    captured = capsys.readouterr()
    assert captured.err == ""
