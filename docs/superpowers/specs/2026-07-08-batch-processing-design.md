# Batch Processing Design

## Goal
Let the user apply an operation to every matching file in a directory in one request (e.g., "remove the password from all files in this folder"), for both menu mode and AI mode.

## Scope
Batch support is added for six single-file operations:
- Remove password
- Add password (encrypt)
- Rotate
- Compress
- Convert DOCX to PDF
- Split (each file into individual pages)

Out of scope: merge, insert, and image-to-PDF conversion (these already combine multiple files by nature), and reorder/delete-pages/extract-pages (a shared page range or page order across files with different page counts is unsafe to assume).

## Architecture

### `lib/batch.py` (new module)
Generic engine, independent of any single op:

- `discover_files(folder, extensions) -> list[str]` — non-recursive, case-insensitive extension filter, sorted alphabetically.
- `run_batch(files, process_one) -> str` — calls `process_one(file)` for each file, catching exceptions so one failure doesn't stop the batch (continue-on-error). Builds a summary string:

  ```
  Batch complete: 4/5 succeeded.
    [OK] invoice1.pdf -> unlocked_invoice1.pdf
    [OK] invoice2.pdf -> unlocked_invoice2.pdf
    [FAIL] invoice3.pdf: Error: Incorrect password.
    [OK] invoice4.pdf -> unlocked_invoice4.pdf
    [OK] invoice5.pdf -> unlocked_invoice5.pdf
  ```

Six public wrapper functions, one per batchable op, each delegating per-file work to the existing single-file function in its original module (no changes to those modules):

- `batch_remove_password(input_folder, password, output_folder=None)`
- `batch_add_password(input_folder, password, output_folder=None)`
- `batch_rotate_pdf(input_folder, degrees, output_folder=None, page_choice=None, page_range_input=None)`
- `batch_compress_pdf(input_folder, output_folder=None)`
- `batch_convert_docx_to_pdf(input_folder, output_folder=None)`
- `batch_split_pdf(input_folder, output_folder=None, split_mode=None, range_string=None)`

Default output location matches each op's existing single-file default: same folder as the input file, unless a common `output_folder` is given.

**Split's special case:** `split_pdf` always writes `page_1.pdf`, `page_2.pdf`, etc. into one folder, so batching it directly across files would collide. `batch_split_pdf` creates a per-source subfolder (`<stem>_pages/`) next to each file (or inside the given `output_folder`) so outputs never collide.

## Menu mode (`main.py`)
No new menu numbers. For each of the 6 batchable menu options, after selecting it the user is asked:

```
Process a single file or all files in a folder? (1=single, 2=folder, default 1)
```

Choosing 2 prompts for a folder path and the shared parameters (password, degrees, etc. — same prompts as today), then calls the matching `batch_<op>` and prints the summary.

## AI mode (`lib/agent.py`)
Six new granular `StructuredTool`s, one per operation (matches project convention: tools stay atomic, no combined tools):

- `tool_batch_remove_password`
- `tool_batch_add_password`
- `tool_batch_rotate_pdf`
- `tool_batch_compress_pdf`
- `tool_batch_convert_docx_to_pdf`
- `tool_batch_split_pdf`

Each validates `input_folder` is a directory and delegates to the matching `lib.batch.batch_<op>` function. The system prompt is updated with a rule: if the user names a folder, or says "all"/"every" file, use the `tool_batch_*` variant instead of the single-file tool.

## Error handling
Continue-on-error: a failure on one file is recorded in the summary but does not stop the rest of the batch.

## Testing
`tests/test_batch.py`:
- `discover_files`: extension filtering, sorting, non-recursive behavior, empty folder.
- `run_batch`: continue-on-error behavior and summary formatting, using mocked per-file operations.
