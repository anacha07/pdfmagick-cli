import io
import os
import shutil

from PIL import Image
from pypdf import PdfReader, PdfWriter

COMPRESSION_LEVELS = {
    "low": {
        "description": "Lossless — max stream compression and duplicate removal (best quality)",
        "stream_level": 9,
        "image_quality": None,
        "max_image_dim": None,
    },
    "medium": {
        "description": "Balanced — recompresses images (JPEG quality 75, max 1800px) + lossless optimizations",
        "stream_level": 9,
        "image_quality": 75,
        "max_image_dim": 1800,
    },
    "high": {
        "description": "Maximum — aggressive image compression (JPEG quality 45, max 1200px) for smallest size",
        "stream_level": 9,
        "image_quality": 45,
        "max_image_dim": 1200,
    },
}

_LEVEL_CHOICES = {
    "1": "low",
    "2": "medium",
    "3": "high",
    "low": "low",
    "medium": "medium",
    "high": "high",
}

_RECOMPRESSIBLE_MODES = ("RGB", "L", "CMYK")


def normalize_compression_level(level):
    """Normalizes a compression level string ('low'/'medium'/'high' or '1'/'2'/'3'). Returns None if invalid."""
    if level is None:
        return None
    return _LEVEL_CHOICES.get(str(level).strip().lower())


def format_compression_level_prompt():
    """Returns a user-facing description of the available compression levels."""
    lines = ["Please choose a compression level:"]
    for idx, name in enumerate(("low", "medium", "high"), start=1):
        lines.append(f"  {idx}. {name} — {COMPRESSION_LEVELS[name]['description']}")
    return "\n".join(lines)


def prompt_compression_level():
    """Interactively prompts the user to select a compression level."""
    print(format_compression_level_prompt())
    while True:
        choice = input("Enter compression level (1-3 or low/medium/high) (Ctrl+C to cancel): ").strip()
        normalized = normalize_compression_level(choice)
        if normalized is not None:
            return normalized
        print("Invalid choice. Please enter low, medium, or high (or 1, 2, 3).")


def _format_size(num_bytes):
    if num_bytes >= 1024 * 1024:
        return f"{num_bytes / (1024 * 1024):.2f} MB"
    if num_bytes >= 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes} B"


def _optimize_page_images(page, writer, image_quality, max_image_dim, processed_ids):
    """Recompresses and optionally downsamples eligible embedded images on a page if smaller."""
    for img in page.images:
        ref = img.indirect_reference
        if ref is None:
            continue
        idnum = ref.idnum
        if idnum in processed_ids:
            continue
        processed_ids.add(idnum)

        try:
            orig_obj = ref.get_object()
            # Preserve images with transparency/alpha masks so backgrounds don't turn black
            if "/SMask" in orig_obj or "/Mask" in orig_obj:
                continue

            orig_raw = getattr(orig_obj, "_data", None)
            if orig_raw is None:
                continue

            pil_img = img.image
            if pil_img is None or pil_img.mode not in _RECOMPRESSIBLE_MODES:
                continue

            candidate = pil_img.copy()
            if max_image_dim and max(candidate.size) > max_image_dim:
                candidate.thumbnail((max_image_dim, max_image_dim), Image.Resampling.LANCZOS)

            buf = io.BytesIO()
            candidate.save(buf, "PDF", quality=image_quality, optimize=True)
            buf.seek(0)

            temp_reader = PdfReader(buf)
            new_obj = temp_reader.pages[0].images[0].indirect_reference.get_object()
            new_raw = getattr(new_obj, "_data", None)

            if new_raw is not None and len(new_raw) < len(orig_raw):
                writer._objects[idnum - 1] = new_obj
                new_obj.indirect_reference = ref
        except Exception:
            # Leave any unsupported or exotic image stream untouched
            continue


def compress_pdf(
    input_file: str,
    output_folder: str = None,
    output_filename: str = None,
    level: str = None,
):
    """
    Compresses a PDF file at the specified level ('low', 'medium', or 'high').
    Prompts interactively if level is not provided.
    """
    if not os.path.isfile(input_file):
        return f"Error: The file '{input_file}' was not found."

    if level is None:
        normalized_level = prompt_compression_level()
    else:
        normalized_level = normalize_compression_level(level)
        if normalized_level is None:
            return (
                f"Error: Invalid compression level '{level}'. "
                "Choose one of: low, medium, high."
            )

    if not output_folder:
        output_folder = os.path.dirname(input_file)

    if output_folder and not os.path.exists(output_folder):
        os.makedirs(output_folder, exist_ok=True)

    if not output_filename:
        output_filename = f"compressed_{os.path.basename(input_file)}"

    output_path = os.path.join(output_folder, output_filename)
    config = COMPRESSION_LEVELS[normalized_level]

    try:
        original_size = os.path.getsize(input_file)
        writer = PdfWriter(clone_from=input_file)

        if config["image_quality"] is not None:
            processed_ids = set()
            for page in writer.pages:
                _optimize_page_images(
                    page=page,
                    writer=writer,
                    image_quality=config["image_quality"],
                    max_image_dim=config["max_image_dim"],
                    processed_ids=processed_ids,
                )

        for page in writer.pages:
            page.compress_content_streams(level=config["stream_level"])

        writer.compress_identical_objects(
            remove_duplicates=True,
            remove_unreferenced=True,
        )

        out_buf = io.BytesIO()
        writer.write(out_buf)
        compressed_bytes = out_buf.getvalue()

        if len(compressed_bytes) < original_size or os.path.abspath(input_file) == os.path.abspath(output_path):
            with open(output_path, "wb") as f:
                f.write(compressed_bytes)
            final_size = len(compressed_bytes)
        else:
            shutil.copy2(input_file, output_path)
            final_size = original_size

        if original_size > 0 and final_size < original_size:
            saved_pct = ((original_size - final_size) / original_size) * 100
            summary = f"{_format_size(original_size)} -> {_format_size(final_size)}, -{saved_pct:.1f}%"
        else:
            summary = f"{_format_size(original_size)} -> {_format_size(final_size)}, already optimal"

        return f"Successfully compressed PDF ({normalized_level}): {output_path} ({summary})"
    except Exception as e:
        return f"Error compressing PDF: {e}"
