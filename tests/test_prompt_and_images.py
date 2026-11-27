import hashlib
import io

import pytest
from PIL import Image

from rxbench.inference import image_loader as il
from rxbench.inference.prompt_loader import load_prompt, prompt_from_bytes
from tests.conftest import image_bytes, make_image


# ---------------------------------------------------------------- the prompt

# SHA-256 of prompts/verbatim_transcription_prompt_v2.txt, as recorded in every experiment under results/.
PROMPT_SHA256 = "3eeeae75ece09509db9e2df8e2a785f3922d4b340848b487d6715355f62936ea"


def test_prompt_is_complete_and_unmodified(ctx):
    p = load_prompt(ctx.prompt_path)
    assert ctx.prompt_path.name == "verbatim_transcription_prompt_v2.txt"
    assert p.sha256 == hashlib.sha256(ctx.prompt_path.read_bytes()).hexdigest() == PROMPT_SHA256
    assert p.text == ctx.prompt_path.read_bytes().decode("utf-8")           # no stripping or rewriting
    assert p.text.startswith("# VERBATIM PROMPT: ZERO-SHOT MEDICAL PRESCRIPTION AND OPD NOTE TRANSCRIPTION")
    assert p.text.rstrip().endswith("faithful transcription and transparent uncertainty.")
    for heading in ("## ROLE", "# 1. PRIMARY OBJECTIVE", "# 2. CRITICAL RULE: PRINTED TEXT", "# 3. WHOLE-PAGE UNDERSTANDING",
                    "# 4. VERBATIM TRANSCRIPTION", "# 5. READING ORDER AND LINES", "# 6. SYMBOLS AND PLAIN TEXT",
                    "# 7. REQUIRED OUTPUT FORMAT", "## Verbatim transcription", "# 8. STRICT CONSTRAINTS"):
        assert heading in p.text, heading
    assert len(p.text) > 10000          # the full prompt, not a summary


def test_prompt_transcribes_printed_text_and_the_config_says_so(ctx):
    p = load_prompt(ctx.prompt_path)
    assert not p.has_printed_text_exclusion          # this prompt transcribes printed form text on purpose
    assert ctx.cfg["prompt"]["require_printed_text_exclusion"] is False


def test_prompt_without_rule_is_detected():
    p = prompt_from_bytes(b"Transcribe the handwriting.")
    assert not p.has_printed_text_exclusion


def test_empty_prompt_rejected():
    with pytest.raises(ValueError):
        prompt_from_bytes(b"  \n")


# ---------------------------------------------------------------- images

def test_plain_image_is_not_altered(png_bytes):
    prepared = il.prepare_image_from_bytes(png_bytes)
    assert prepared.original_size == prepared.size == (320, 240)      # no resizing, no cropping
    assert prepared.transformations == []
    assert prepared.image.tobytes() == Image.open(io.BytesIO(png_bytes)).convert("RGB").tobytes()


def test_pixel_hash_is_deterministic(png_bytes):
    assert il.prepare_image_from_bytes(png_bytes).pixel_sha256 == il.prepare_image_from_bytes(png_bytes).pixel_sha256


def test_mode_conversion_is_recorded():
    prepared = il.prepare_image_from_bytes(image_bytes("PNG", mode="L"))
    assert prepared.image.mode == "RGB"
    assert [t["operation"] for t in prepared.transformations] == ["colour_mode_conversion"]


def test_exif_orientation_is_recorded_and_optional():
    img = make_image(320, 240)
    exif = Image.Exif()
    exif[0x0112] = 6                                            # rotate 90 degrees
    buf = io.BytesIO()
    img.save(buf, format="JPEG", exif=exif)
    rotated = il.prepare_image_from_bytes(buf.getvalue(), apply_exif_orientation=True)
    assert rotated.size == (240, 320) and rotated.original_size == (320, 240)
    assert rotated.transformations[0]["operation"] == "exif_orientation"
    untouched = il.prepare_image_from_bytes(buf.getvalue(), apply_exif_orientation=False)
    assert untouched.size == (320, 240) and untouched.transformations == []


def test_kind_detection_and_rejection(png_bytes, jpeg_bytes, pdf_bytes):
    assert il.detect_kind("a.png", png_bytes) == "image"
    assert il.detect_kind("a.JPEG", jpeg_bytes) == "image"
    assert il.detect_kind("a.jpg", jpeg_bytes) == "image"
    assert il.detect_kind("a.pdf", pdf_bytes) == "pdf"
    with pytest.raises(ValueError):
        il.detect_kind("a.tiff", png_bytes)
    with pytest.raises(ValueError):
        il.detect_kind("a.png", b"not an image")


def test_pdf_pages_render_in_order(pdf_bytes):
    assert il.pdf_page_count(pdf_bytes) == 3
    page = il.render_pdf_page(pdf_bytes, 1, dpi=100)
    assert page.mode == "RGB" and page.width > 0
    with pytest.raises(IndexError):
        il.render_pdf_page(pdf_bytes, 3)


@pytest.mark.parametrize("spec,expected", [(None, [0, 1, 2]), ("all", [0, 1, 2]), ("2", [1]), ("1,3", [0, 2]),
                                           ("2-3", [1, 2]), ("3,1-2", [0, 1, 2])])
def test_page_selection(spec, expected):
    assert il.parse_page_selection(spec, 3) == expected


def test_page_selection_out_of_range():
    with pytest.raises(ValueError):
        il.parse_page_selection("4", 3)
