import os
import re
import time
import warnings
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# Suppress Pydantic V1 compatibility warning from langchain on newer Python versions
warnings.filterwarnings("ignore", message=".*Core Pydantic V1 functionality isn't compatible.*")

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from langchain_core.tools import StructuredTool
from google import genai
from pypdf import PdfReader
from lib.split import split_pdf
from lib.merge import merge_pdfs, merge_specific_files
from lib.password_remover import remove_password
from lib.rotate import rotate_pdf
from lib.reorder import reorder_pdf
from lib.delete_pages import delete_pages
from lib.extract import extract_pages
from lib.insert import insert_pages
from lib.convert import convert_images_to_pdf, convert_docx_to_pdf
from lib.encrypt import add_password
from lib.compress import compress_pdf, format_compression_level_prompt, normalize_compression_level
from lib.batch import (
    batch_remove_password,
    batch_add_password,
    batch_rotate_pdf,
    batch_compress_pdf,
    batch_convert_docx_to_pdf,
    batch_split_pdf,
)
from lib.logger import log as _log
from lib.state import load_state, update_state

# Define wrapper functions for tools
# These wrappers map the tool arguments to the library function arguments

def tool_split_pdf(input_file: str, output_folder: str = None, range_string: str = None):
    """
    Splits a PDF file into individual page files.
    By default (when range_string is omitted), splits ALL pages into separate files.
    Only provide range_string if the user explicitly asks for specific pages (e.g., '1-3, 5, 7-9').
    Each comma-separated range becomes its own file; unlisted pages are skipped.
    To collect pages into ONE file, use tool_extract_pages instead.
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found. Please check the path and try again."
    split_mode = '2' if range_string else '1'
    if not output_folder:
        output_folder = os.path.join(os.path.expanduser("~"), "Downloads")
    return split_pdf(input_file=input_file, output_folder=output_folder, split_mode=split_mode, range_string=range_string)

def tool_merge_all_files_in_folder(input_folder: str, output_filename: str = "merged.pdf"):
    """
    Merges ALL PDF, Image, and Word document (DOCX/DOC) files in the specified input_folder into a single PDF.
    Use this when the user wants to merge everything in a folder.
    """
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."
    # Default output path to Downloads to avoid prompt
    output_path = os.path.join(os.path.expanduser("~"), "Downloads")
    return merge_pdfs(input_folder=input_folder, output_path=output_path, output_filename=output_filename)

def tool_merge_specific_files(file_paths: list[str], output_filename: str = "merged.pdf"):
    """
    Merges specific PDF, Image, or Word document (DOCX/DOC) files into a single PDF.
    file_paths: A list of full absolute paths to the files to merge (e.g., ['C:/Users/user/Downloads/a.pdf', 'C:/Users/user/Downloads/b.pdf']).
    Use this when the user names specific files they want to merge.
    """
    return merge_specific_files(file_paths=file_paths, output_filename=output_filename)

def tool_remove_password(input_file: str, password: str, output_folder: str = None):
    """
    Removes the password from an encrypted PDF file.
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found. Please check the path and try again."
    if not output_folder:
        output_folder = os.path.join(os.path.expanduser("~"), "Downloads")
    # Default filename to avoid prompt
    output_filename = f"unlocked_{os.path.basename(input_file)}"
    return remove_password(input_file=input_file, password=password, output_folder=output_folder, output_filename=output_filename)

def tool_rotate_pdf(input_file: str, degrees: int, output_folder: str = None, page_range_input: str = None):
    """
    Rotates pages in a PDF file.
    degrees: The angle to rotate (90, 180, 270).
    page_range_input: Optional string specifying pages to rotate (e.g., '1, 3-5'). If omitted, rotates ALL pages.
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found. Please check the path and try again."
    if not output_folder:
        output_folder = os.path.dirname(input_file)
    page_choice = '2' if page_range_input else '1'
    return rotate_pdf(input_file=input_file, output_folder=output_folder, degrees=degrees, page_choice=page_choice, page_range_input=page_range_input)

def tool_reorder_pdf(input_file: str, page_order: str, output_folder: str = None,
                     output_filename: str = None, overwrite_input: bool = False):
    """
    Rearranges the pages of a PDF file in a new order.
    Use this when the user wants to reorder, rearrange, or shuffle pages in a PDF.
    input_file: Full absolute path to the PDF file.
    page_order: Comma-separated page numbers in the desired new order (e.g., '3, 1, 2').
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found."
    if not output_folder and not overwrite_input:
        output_folder = os.path.dirname(input_file)
    return reorder_pdf(input_file=input_file, output_folder=output_folder,
                       page_order=page_order, output_filename=output_filename,
                       overwrite_input=overwrite_input)

def tool_delete_pages(input_file: str, page_range: str, output_folder: str = None,
                      output_filename: str = None, overwrite_input: bool = False):
    """
    Deletes (removes) specified pages from a PDF file.
    Use this when the user wants to delete, remove, or drop pages from a PDF.
    input_file: Full absolute path to the PDF file.
    page_range: Pages to delete, e.g. '1-3, 5' to delete pages 1 through 3 and page 5.
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found."
    if not output_folder and not overwrite_input:
        output_folder = os.path.dirname(input_file)
    return delete_pages(input_file=input_file, output_folder=output_folder,
                        page_range=page_range, output_filename=output_filename,
                        overwrite_input=overwrite_input)

def tool_extract_pages(input_file: str, page_range: str, output_folder: str = None,
                       output_filename: str = None):
    """
    Extracts specified pages from a PDF into a new, separate PDF file.
    Use this when the user wants to extract, pull out, or copy specific pages from a PDF.
    input_file: Full absolute path to the PDF file.
    page_range: Pages to extract, e.g. '1-3, 5'.
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found."
    if not output_folder:
        output_folder = os.path.dirname(input_file)
    return extract_pages(input_file=input_file, output_folder=output_folder,
                         page_range=page_range, output_filename=output_filename)

def tool_insert_pages(target_file: str, source_file: str, insert_after: int = -1,
                      page_range: str = None, output_folder: str = None,
                      output_filename: str = None, overwrite_input: bool = False):
    """
    Inserts all (or specific) pages from a source PDF into a target PDF.
    Use this when the user wants to insert, add, append, or combine pages from one PDF into another at a specific position.
    target_file: Full absolute path to the target PDF (the file pages are inserted INTO).
    source_file: Full absolute path to the source PDF (the file pages are taken FROM).
    insert_after: Page number in target after which to insert. 0 = insert at the very beginning. -1 or omit = append at the very end. For example, insert_after=2 inserts after page 2.
    page_range: Optional. Which pages from the source to insert (e.g., '1-3'). If omitted, ALL source pages are inserted.
    """
    if not os.path.isfile(target_file):
        return f"Error: The target file '{target_file}' was not found."
    if not os.path.isfile(source_file):
        return f"Error: The source file '{source_file}' was not found."
    if not output_folder and not overwrite_input:
        output_folder = os.path.dirname(target_file)
    # If insert_after is -1, determine end-of-document
    if insert_after == -1:
        try:
            reader = PdfReader(target_file)
            insert_after = len(reader.pages)
        except Exception:
            insert_after = 0  # fallback
    # Default to all source pages to avoid interactive prompt
    if not page_range:
        try:
            source_reader = PdfReader(source_file)
            page_range = f"1-{len(source_reader.pages)}"
        except Exception:
            page_range = "1"
    return insert_pages(target_file=target_file, source_file=source_file,
                        insert_after=insert_after, output_folder=output_folder,
                        page_range=page_range, output_filename=output_filename,
                        overwrite_input=overwrite_input)

def tool_convert_images_to_pdf(image_paths: list[str], output_filename: str = "converted.pdf"):
    """
    Converts a list of image files (PNG, JPG, JPEG) into a single PDF file.
    image_paths: List of full absolute paths to the images.
    """
    return convert_images_to_pdf(image_paths=image_paths, output_filename=output_filename)

def tool_convert_docx_to_pdf(input_file: str):
    """
    Converts a Word document (DOCX) to a PDF file.
    input_file: Full absolute path to the DOCX file.
    """
    return convert_docx_to_pdf(docx_path=input_file)

def tool_add_password(input_file: str, password: str):
    """
    Adds a password to a PDF file (encrypts it).
    input_file: Full absolute path to the PDF.
    password: The password to set.
    """
    return add_password(input_file=input_file, password=password)

def tool_compress_pdf(input_file: str, level: str = None):
    """
    Compresses a PDF file to reduce its file size.
    input_file: Full absolute path to the PDF.
    level: Compression level — 'low' (lossless, best quality), 'medium' (balanced, recompresses/resizes images), or 'high' (maximum compression, smallest size). REQUIRED: Do not guess or default this if the user did not specify one; ask the user first.
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found. Please check the path and try again."
    normalized_level = normalize_compression_level(level)
    if normalized_level is None:
        if level is None:
            return format_compression_level_prompt()
        return f"Error: Invalid compression level '{level}'. {format_compression_level_prompt()}"
    return compress_pdf(input_file=input_file, level=normalized_level)

def tool_batch_remove_password(input_folder: str, password: str, output_folder: str = None):
    """
    Removes the same password from every encrypted PDF in a folder.
    Use this when the user wants to unlock or remove the password from ALL files, or every file, in a directory.
    """
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."
    return batch_remove_password(input_folder=input_folder, password=password, output_folder=output_folder)

def tool_batch_add_password(input_folder: str, password: str, output_folder: str = None):
    """
    Adds the same password to (encrypts) every PDF in a folder.
    Use this when the user wants to encrypt ALL files, or every file, in a directory.
    """
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."
    return batch_add_password(input_folder=input_folder, password=password, output_folder=output_folder)

def tool_batch_rotate_pdf(input_folder: str, degrees: int, output_folder: str = None, page_range_input: str = None):
    """
    Rotates every PDF in a folder by the same degrees.
    Use this when the user wants to rotate ALL files, or every file, in a directory.
    page_range_input: Optional string specifying pages to rotate in each file (e.g., '1, 3-5'). If omitted, rotates ALL pages of every file.
    """
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."
    return batch_rotate_pdf(input_folder=input_folder, degrees=degrees, output_folder=output_folder, page_range_input=page_range_input)

def tool_batch_compress_pdf(input_folder: str, output_folder: str = None, level: str = None):
    """
    Compresses every PDF in a folder.
    Use this when the user wants to compress ALL files, or every file, in a directory.
    level: Compression level — 'low' (lossless, best quality), 'medium' (balanced, recompresses/resizes images), or 'high' (maximum compression, smallest size). REQUIRED: Do not guess or default this if the user did not specify one; ask the user first.
    """
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."
    normalized_level = normalize_compression_level(level)
    if normalized_level is None:
        if level is None:
            return format_compression_level_prompt()
        return f"Error: Invalid compression level '{level}'. {format_compression_level_prompt()}"
    return batch_compress_pdf(input_folder=input_folder, output_folder=output_folder, level=normalized_level)

def tool_batch_convert_docx_to_pdf(input_folder: str, output_folder: str = None):
    """
    Converts every Word document (DOCX/DOC) in a folder to PDF.
    Use this when the user wants to convert ALL Word documents, or every Word document, in a directory.
    """
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."
    return batch_convert_docx_to_pdf(input_folder=input_folder, output_folder=output_folder)

def tool_batch_split_pdf(input_folder: str, output_folder: str = None, range_string: str = None):
    """
    Splits every PDF in a folder into pages. Each source file's pages go into their own '<name>_pages' subfolder to avoid filename collisions.
    Use this when the user wants to split ALL files, or every file, in a directory.
    """
    if not os.path.isdir(input_folder):
        return f"Error: The folder '{input_folder}' does not exist. Please check the path and try again."
    return batch_split_pdf(input_folder=input_folder, output_folder=output_folder, range_string=range_string)

# Define Tools - use StructuredTool for better schema definition
tools = [
    StructuredTool.from_function(tool_split_pdf),
    StructuredTool.from_function(tool_merge_all_files_in_folder),
    StructuredTool.from_function(tool_merge_specific_files),
    StructuredTool.from_function(tool_remove_password),
    StructuredTool.from_function(tool_rotate_pdf),
    StructuredTool.from_function(tool_reorder_pdf),
    StructuredTool.from_function(tool_delete_pages),
    StructuredTool.from_function(tool_extract_pages),
    StructuredTool.from_function(tool_insert_pages),
    StructuredTool.from_function(tool_convert_images_to_pdf),
    StructuredTool.from_function(tool_convert_docx_to_pdf),
    StructuredTool.from_function(tool_add_password),
    StructuredTool.from_function(tool_compress_pdf),
    StructuredTool.from_function(tool_batch_remove_password),
    StructuredTool.from_function(tool_batch_add_password),
    StructuredTool.from_function(tool_batch_rotate_pdf),
    StructuredTool.from_function(tool_batch_compress_pdf),
    StructuredTool.from_function(tool_batch_convert_docx_to_pdf),
    StructuredTool.from_function(tool_batch_split_pdf),
]

SYSTEM_PROMPT_TEMPLATE = (
    "You are a helpful assistant that manages PDF files. "
    "IMPORTANT: All tool names start with 'tool_'. You MUST use the exact tool names listed below. "
    "Do NOT invent or shorten tool names. The available tools are: "
    "1) tool_split_pdf — split a PDF into individual pages or by custom ranges. "
    "2) tool_merge_all_files_in_folder — merge all files in a folder into one PDF. "
    "3) tool_merge_specific_files — merge specific named files into one PDF. "
    "4) tool_remove_password — remove password from an encrypted PDF. "
    "5) tool_rotate_pdf — rotate pages in a PDF. "
    "6) tool_reorder_pdf — rearrange pages in a PDF in a new order. "
    "7) tool_delete_pages — delete specific pages from a PDF. "
    "8) tool_extract_pages — extract specific pages into a new PDF. "
    "9) tool_insert_pages — insert pages from one PDF into another at a given position (use insert_after=-1 to append at the end). "
    "10) tool_convert_images_to_pdf — convert a list of images (PNG, JPG) to a single PDF. "
    "11) tool_convert_docx_to_pdf — convert a Word document (DOCX) to PDF. "
    "12) tool_add_password — add a password to (encrypt) a PDF. "
    "13) tool_compress_pdf — compress a PDF to reduce file size. "
    "14) tool_batch_remove_password — remove the same password from every PDF in a folder. "
    "15) tool_batch_add_password — add the same password to every PDF in a folder. "
    "16) tool_batch_rotate_pdf — rotate every PDF in a folder by the same degrees. "
    "17) tool_batch_compress_pdf — compress every PDF in a folder. "
    "18) tool_batch_convert_docx_to_pdf — convert every Word document in a folder to PDF. "
    "19) tool_batch_split_pdf — split every PDF in a folder into pages. "
    "CRITICAL: You must construct full absolute file paths. "
    "If the user says 'Downloads', assume '{downloads_path}'. "
    "IMPORTANT: When the user asks to split a PDF without specifying pages, "
    "split ALL pages into individual files by calling the split tool without a range_string. "
    "Do NOT ask the user for clarification—just do the split. "
    "Only ask for a range if the user's request is ambiguous about WHICH file to split, not HOW to split. "
    "When the user wants to insert or append a PDF into another, use tool_insert_pages. "
    "IMPORTANT: When the user asks to compress a PDF (single file or a folder) WITHOUT specifying "
    "a compression level (low, medium, or high), do NOT assume a default and do NOT call the compress tool yet. "
    "Ask a follow-up question asking which level they want, briefly explaining: "
    "low (lossless, best quality), medium (balanced, recompresses/resizes images), or "
    "high (maximum compression, smallest file size). "
    "IMPORTANT: When the user names a folder/directory instead of a single file, or says 'all', 'every', "
    "or 'each' file, use the matching tool_batch_* tool (passing input_folder) instead of the single-file tool. "
    "Batch tools only exist for: remove password, add password, rotate, compress, convert docx to pdf, and split. "
    "For any other operation requested on a whole folder, explain that batch mode isn't supported for that operation. "
    "If you can't satisfy the request with the tools, explain why."
)


DEFAULT_MODEL = "gemini-4-helium"

# Priority list of general-purpose text/tool models ordered by capability
# among free-tier-eligible models first (so free-tier keys don't hit billing errors).
# Note: gemini-4-carbon and gemini-4-neon are paid-only; gemini-4-argon is retired
# and routes to Carbon. Floating "-latest" aliases auto-update to newer releases.
PRIORITY_MODELS = [
    # Gemini 4 (free-tier eligible; significantly more capable than 3.x Flash)
    "gemini-4-helium",
    "gemini-helium",
    "gemini-4-hydrogen",
    # Floating Flash alias (auto-rotates to newest Flash release)
    "gemini-flash-latest",
    # Gemini 3.x Flash series
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3-flash-preview",
    # Gemini Flash-Lite series (lightweight, high-throughput)
    "gemini-flash-lite-latest",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.1-flash-lite-preview",
    # Gemini 2.5 fallbacks (free-tier eligible)
    "gemini-2.5-pro",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    # Paid-only / Pro frontier models (kept last as fallback if none above exist)
    "gemini-4-carbon",
    "gemini-4-neon",
    "gemini-pro-latest",
    "gemini-3.1-pro-preview",
]

# Specialized model families that should not be selected for CLI tool calling.
_EXCLUDED_MODEL_KEYWORDS = (
    "tts",
    "image",
    "nano-banana",
    "transcribe",
    "live",
    "audio",
    "embedding",
    "robotics",
    "computer-use",
    "decision",
    "omni",
    "customtools",
)


def _is_text_generation_model(model):
    """Returns True if the API model object is a general-purpose Gemini text model."""
    name = model.name.replace("models/", "")
    if not name.startswith("gemini-"):
        return False
    if any(keyword in name for keyword in _EXCLUDED_MODEL_KEYWORDS):
        return False
    actions = getattr(model, "supported_actions", None)
    if actions is not None and "generateContent" not in actions:
        return False
    return True


def _model_version_key(name):
    """Ranks Gemini model names by version, stability, and capability tier."""
    match = re.match(r"^gemini-(\d+)(?:\.(\d+))?", name)
    major = int(match.group(1)) if match else 0
    minor = int(match.group(2)) if (match and match.group(2)) else 0
    is_stable = 0 if "preview" in name else 1
    # Capability order within a version (carbon > neon > helium > hydrogen > pro > flash > flash-lite).
    if "carbon" in name:
        tier = 6
    elif "neon" in name:
        tier = 5
    elif "helium" in name:
        tier = 4
    elif "hydrogen" in name:
        tier = 3
    elif "pro" in name:
        tier = 2
    elif "flash-lite" in name:
        tier = 0
    elif "flash" in name:
        tier = 1
    else:
        tier = -1
    return (major, minor, is_stable, tier, name)


# In-memory cache of the selected model and ordered candidate list for the current session
_cached_model = None
_cached_candidates = None
_cached_api_key = None
_cooldowns = None

COOLDOWN_STATE_KEY = "model_cooldowns"
ZERO_QUOTA_COOLDOWN_SECONDS = 24 * 3600
PER_MINUTE_COOLDOWN_SECONDS = 60.0
UNAVAILABLE_COOLDOWN_SECONDS = 30.0
DAILY_RESET_BUFFER_SECONDS = 10.0

try:
    _PACIFIC_TZ = ZoneInfo("America/Los_Angeles")
except (ZoneInfoNotFoundError, KeyError, ValueError):
    _PACIFIC_TZ = None


class AllModelsExhaustedError(RuntimeError):
    """Raised when every candidate Gemini model is currently in cooldown."""

    def __init__(self, earliest_available_ts, last_error=None):
        self.earliest_available_ts = earliest_available_ts
        self.last_error = last_error
        when = _format_timestamp(earliest_available_ts)
        message = f"All available Gemini models are currently in cooldown. Earliest retry: {when}."
        if last_error:
            message += f" Last error: {last_error}"
        super().__init__(message)


def _format_timestamp(ts):
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")


def _next_pacific_midnight(now=None):
    """Returns epoch timestamp for next 00:00:00 America/Los_Angeles (+buffer)."""
    now = time.time() if now is None else now
    if _PACIFIC_TZ is None:
        return now + ZERO_QUOTA_COOLDOWN_SECONDS
    current_pt = datetime.fromtimestamp(now, tz=_PACIFIC_TZ)
    next_date = current_pt.date() + timedelta(days=1)
    next_midnight_pt = datetime(
        next_date.year, next_date.month, next_date.day, 0, 0, 0, tzinfo=_PACIFIC_TZ
    )
    return next_midnight_pt.timestamp() + DAILY_RESET_BUFFER_SECONDS


def _parse_retry_delay(value):
    """Parses a Google RPC RetryInfo retryDelay value (e.g. '42s' or '1.5s') into seconds."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value) if value >= 0 else None
    match = re.match(r"^\s*(\d+(?:\.\d+)?)\s*s?\s*$", str(value))
    return float(match.group(1)) if match else None


def _extract_error_details(exc):
    """Extracts structured Google RPC error detail dicts from an exception chain."""
    details = []
    seen = set()
    current = exc
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        raw = getattr(current, "details", None)
        if isinstance(raw, dict):
            nested = raw.get("error", raw).get("details")
            if isinstance(nested, list):
                details.extend(item for item in nested if isinstance(item, dict))
        elif isinstance(raw, list):
            details.extend(item for item in raw if isinstance(item, dict))
        current = getattr(current, "__cause__", None) or getattr(current, "__context__", None)
    return details


def _get_error_status_code(exc):
    """Extracts an HTTP status code from an exception chain if present."""
    seen = set()
    current = exc
    while current is not None and id(current) not in seen:
        seen.add(id(current))
        for attr in ("code", "status_code"):
            val = getattr(current, attr, None)
            if isinstance(val, int):
                return val
        current = getattr(current, "__cause__", None) or getattr(current, "__context__", None)
    return None


def _classify_retryable_error(exc, now=None):
    """Inspects an exception and returns (until_ts, reason, metric) if retryable, else None."""
    now = time.time() if now is None else now
    message = str(exc)
    msg_lower = message.lower()
    code = _get_error_status_code(exc)
    details = _extract_error_details(exc)

    retry_delay = None
    quota_values = []
    quota_limits = []
    quota_metrics = []

    for item in details:
        detail_type = str(item.get("@type", ""))
        if "RetryInfo" in detail_type or "retryDelay" in item or "retry_delay" in item:
            parsed = _parse_retry_delay(item.get("retryDelay", item.get("retry_delay")))
            if parsed is not None:
                retry_delay = parsed if retry_delay is None else max(retry_delay, parsed)

        if "QuotaFailure" in detail_type or "violations" in item:
            for violation in item.get("violations", []) or []:
                if not isinstance(violation, dict):
                    continue
                if "quotaValue" in violation:
                    quota_values.append(str(violation["quotaValue"]))
                if "quotaId" in violation:
                    quota_limits.append(str(violation["quotaId"]))
                if "quotaMetric" in violation:
                    quota_metrics.append(str(violation["quotaMetric"]))

        metadata = item.get("metadata")
        if isinstance(metadata, dict):
            if "quota_limit_value" in metadata:
                quota_values.append(str(metadata["quota_limit_value"]))
            if "quota_limit" in metadata:
                quota_limits.append(str(metadata["quota_limit"]))
            if "quota_metric" in metadata:
                quota_metrics.append(str(metadata["quota_metric"]))

    metric_label = quota_metrics[0] if quota_metrics else (quota_limits[0] if quota_limits else "")

    # 1. Explicit 429 / RESOURCE_EXHAUSTED / quota detection
    is_quota_error = (
        code == 429
        or bool(quota_values or quota_limits or quota_metrics)
        or any(
            marker in msg_lower
            for marker in (
                "429",
                "resource_exhausted",
                "resource exhausted",
                "quota",
                "rate limit",
                "rate_limit",
                "too many requests",
                "billing is not enabled",
                "requires a billing account",
                "paid tier",
                "paid_tier",
            )
        )
    )

    if is_quota_error:
        combined_limits = " ".join(quota_limits + quota_metrics).lower()

        if any(val.strip() == "0" for val in quota_values) or re.search(
            r"\blimit\s*[:=]\s*0\b", msg_lower
        ) or re.search(r"['\"]quota_limit_value['\"]\s*:\s*['\"]?0['\"]?", msg_lower):
            return (
                now + ZERO_QUOTA_COOLDOWN_SECONDS,
                "zero quota (quota_limit_value=0)",
                metric_label,
            )

        if any(
            token in combined_limits for token in ("perday", "per_day", "rpd")
        ) or any(
            token in msg_lower for token in ("per day", "perday", "daily quota", "rpd")
        ):
            return (
                _next_pacific_midnight(now),
                "daily quota exhausted (PerDay)",
                metric_label,
            )

        if any(
            token in combined_limits for token in ("perminute", "per_minute", "rpm", "tpm")
        ) or any(
            token in msg_lower for token in ("per minute", "perminute", "rpm", "tpm")
        ):
            delay = max(PER_MINUTE_COOLDOWN_SECONDS, retry_delay or 0.0)
            return (
                now + delay,
                "per-minute quota exhausted (PerMinute)",
                metric_label,
            )

        if any(
            token in msg_lower
            for token in (
                "billing is not enabled",
                "requires a billing account",
                "paid tier",
                "paid_tier",
            )
        ):
            return (
                now + ZERO_QUOTA_COOLDOWN_SECONDS,
                "billing/paid tier required",
                metric_label,
            )

        # Fallback heuristic for unstructured 429
        delay = max(PER_MINUTE_COOLDOWN_SECONDS, retry_delay or 0.0)
        return (
            now + delay,
            "rate limit / quota exhausted",
            metric_label,
        )

    # 2. Transient 503 UNAVAILABLE / overloaded
    is_unavailable = (
        code == 503
        or "503" in msg_lower
        or "service unavailable" in msg_lower
        or "model is overloaded" in msg_lower
        or "overloaded" in msg_lower
        or bool(re.search(r"status['\"]?\s*[:=]\s*['\"]?unavailable", msg_lower))
    )
    if is_unavailable:
        return (
            now + UNAVAILABLE_COOLDOWN_SECONDS,
            "service unavailable (503/overloaded)",
            "",
        )

    return None


def _get_cooldowns(now=None):
    """Loads cooldown entries from shared runtime state, pruning expired ones."""
    global _cooldowns
    now = time.time() if now is None else now
    if _cooldowns is None:
        raw = load_state().get(COOLDOWN_STATE_KEY, {})
        _cooldowns = raw if isinstance(raw, dict) else {}

    active = {}
    pruned = False
    for model, entry in _cooldowns.items():
        if isinstance(entry, dict) and isinstance(entry.get("until"), (int, float)):
            if entry["until"] > now:
                active[model] = entry
            else:
                pruned = True
        else:
            pruned = True

    if pruned:
        _cooldowns = active
        update_state(COOLDOWN_STATE_KEY, _cooldowns)
    else:
        _cooldowns = active
    return _cooldowns


def _is_model_available(model, now=None):
    return model not in _get_cooldowns(now)


def _mark_model_unavailable(model, until_ts, reason, metric="", now=None):
    global _cooldowns
    cooldowns = _get_cooldowns(now)
    entry = {"until": float(until_ts), "reason": reason}
    if metric:
        entry["metric"] = metric
    cooldowns[model] = entry
    _cooldowns = cooldowns
    update_state(COOLDOWN_STATE_KEY, _cooldowns)

    until_str = _format_timestamp(until_ts)
    metric_part = f", metric={metric}" if metric else ""
    _log("MODEL_COOLDOWN", f"model={model}, reason={reason}{metric_part}, until={until_str}")


def _earliest_cooldown_expiry(models, now=None):
    cooldowns = _get_cooldowns(now)
    expiries = [cooldowns[m]["until"] for m in models if m in cooldowns]
    return min(expiries) if expiries else (time.time() if now is None else now)


def _order_candidates(available_models):
    """Orders eligible model names by PRIORITY_MODELS, then remaining by capability."""
    priority_present = [m for m in PRIORITY_MODELS if m in available_models]
    remaining = sorted(
        (m for m in available_models if m not in priority_present),
        key=_model_version_key,
        reverse=True,
    )
    return priority_present + remaining


def _discover_candidates(api_key):
    """Fetches and caches eligible candidate models from the Gemini API."""
    global _cached_candidates, _cached_api_key
    if _cached_candidates and _cached_api_key == api_key:
        return _cached_candidates

    try:
        client = genai.Client(api_key=api_key)
    except Exception as e:
        print(f"Error initializing GenAI client: {e}")
        return []

    print("Checking model availability...")
    try:
        available_models = [
            m.name.replace("models/", "")
            for m in client.models.list()
            if _is_text_generation_model(m)
        ]
        candidates = _order_candidates(available_models)
        if candidates:
            _cached_candidates = candidates
            _cached_api_key = api_key
            return candidates
    except Exception as e:
        print(f"Error listing models: {e}")

    return []


def _get_candidate_chain(api_key, allow_discovery=True):
    """Returns ordered candidate models, putting GEMINI_MODEL first when set."""
    override_model = os.environ.get("GEMINI_MODEL", "").strip()
    if _cached_candidates and _cached_api_key == api_key:
        base = list(_cached_candidates)
    elif allow_discovery:
        base = _discover_candidates(api_key) or list(PRIORITY_MODELS)
    else:
        base = list(PRIORITY_MODELS)

    if override_model:
        return [override_model] + [m for m in base if m != override_model]
    return base


def _get_fallback_candidates(api_key, tried_models):
    """Returns remaining non-cooldown candidate models after a retryable error."""
    chain = _get_candidate_chain(api_key, allow_discovery=False)
    return [m for m in chain if m not in tried_models and _is_model_available(m)]


def get_available_model(api_key):
    """
    Finds the best currently available Gemini model for tool calling.
    Tries GEMINI_MODEL first when set (falling back if it is in cooldown), then
    selects the first non-cooldown model from the cached candidate chain.
    """
    global _cached_model, _cached_candidates, _cached_api_key

    override_model = os.environ.get("GEMINI_MODEL", "").strip()
    if override_model:
        if _is_model_available(override_model):
            return override_model
        entry = _get_cooldowns().get(override_model, {})
        reason = entry.get("reason", "in cooldown")
        until_str = _format_timestamp(entry["until"]) if "until" in entry else "unknown"
        chain = _get_candidate_chain(api_key, allow_discovery=True)
        for model_name in chain:
            if _is_model_available(model_name):
                print(
                    f"Model override '{override_model}' is unavailable ({reason}, until {until_str}). "
                    f"Falling back to '{model_name}'."
                )
                return model_name
        raise AllModelsExhaustedError(_earliest_cooldown_expiry(chain))

    if _cached_candidates and _cached_api_key == api_key:
        candidates = _cached_candidates
    else:
        candidates = _discover_candidates(api_key)

    if candidates:
        for model_name in candidates:
            if _is_model_available(model_name):
                if _cached_model != model_name or _cached_api_key != api_key:
                    label = "Selected model" if model_name in PRIORITY_MODELS else "Selected fallback model"
                    print(f"{label}: {model_name}")
                _cached_model = model_name
                _cached_api_key = api_key
                return model_name
        raise AllModelsExhaustedError(_earliest_cooldown_expiry(candidates))

    # Fallback to the default model if discovery fails (do not cache failed lookups)
    print(f"Warning: Could not verify any model. Defaulting to {DEFAULT_MODEL}.")
    return DEFAULT_MODEL


def _extract_text_content(content):
    """Normalizes LangChain message content (str or list of content blocks) into plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("type") == "text":
                text = item.get("text")
                if isinstance(text, str):
                    parts.append(text)
        return "\n".join(part for part in parts if part)
    if content is None:
        return ""
    return str(content)


def process_command(text, history=None):
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return "Error: GOOGLE_API_KEY environment variable not set."

    user_home = os.path.expanduser("~").replace("\\", "/")
    downloads_path = f"{user_home}/Downloads"
    system_prompt = SYSTEM_PROMPT_TEMPLATE.format(downloads_path=downloads_path)

    override_model = os.environ.get("GEMINI_MODEL", "").strip()
    try:
        model_name = get_available_model(api_key)
    except AllModelsExhaustedError as e:
        return f"AI Error: {e}"

    tried_models = set()
    last_error = None
    messages = list(history) if history else []
    messages.append(("human", text))

    while model_name:
        tried_models.add(model_name)
        try:
            llm = ChatGoogleGenerativeAI(model=model_name, google_api_key=api_key)
            agent = create_agent(llm, tools, system_prompt=system_prompt)
            result = agent.invoke({"messages": messages})

            # Gemini sometimes emits an empty final AIMessage right after a tool call
            # (the tool still ran; the model just added no wrap-up text). Walk backwards
            # to the last message with actual content so the tool's result isn't lost.
            for message in reversed(result["messages"]):
                text_content = _extract_text_content(message.content)
                if text_content.strip():
                    return text_content
            return "The request completed, but no response was generated."

        except Exception as e:
            last_error = e
            classification = _classify_retryable_error(e)
            if classification is None:
                return f"AI Error: {e}"

            until_ts, reason, metric = classification
            _mark_model_unavailable(model_name, until_ts, reason, metric)

            remaining = _get_fallback_candidates(api_key, tried_models)
            if not remaining:
                chain = _get_candidate_chain(api_key, allow_discovery=False)
                all_pool = tried_models.union(chain)
                if len(tried_models) > 1 or any(not _is_model_available(m) for m in all_pool):
                    earliest = _earliest_cooldown_expiry(all_pool)
                    return f"AI Error: {AllModelsExhaustedError(earliest, last_error)}"
                return f"AI Error: {e}"

            next_model = remaining[0]
            until_str = _format_timestamp(until_ts)
            if override_model and model_name == override_model:
                print(
                    f"Model override '{model_name}' unavailable ({reason}, cooldown until {until_str}). "
                    f"Falling back to '{next_model}'..."
                )
            else:
                print(
                    f"Model '{model_name}' unavailable ({reason}, cooldown until {until_str}). "
                    f"Falling back to '{next_model}'..."
                )
            model_name = next_model

    return f"AI Error: {last_error}"
