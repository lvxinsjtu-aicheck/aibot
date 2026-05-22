from typing import Tuple
from PIL import Image
import pytesseract
import os


def ocr_image(path: str) -> Tuple[str, float]:
    """Run OCR on image and return recognized text and a naive confidence score (0-1)."""
    tesseract_cmd = os.getenv("TESSERACT_CMD")
    if tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    img = Image.open(path)
    try:
        text = pytesseract.image_to_string(img, lang='chi_sim+eng')
    except pytesseract.pytesseract.TesseractNotFoundError as exc:
        raise RuntimeError(
            "Tesseract executable not found. Please install the Tesseract OCR engine and ensure it is on your PATH. "
            "On Windows, install from https://github.com/tesseract-ocr/tesseract/releases and restart the terminal. "
            "If it is installed but not on PATH, set the environment variable TESSERACT_CMD or add its folder to PATH."
        ) from exc
    except Exception as exc:
        raise RuntimeError(f"OCR failed: {exc}") from exc

    # naive confidence: longer text => more confident (placeholder)
    conf = min(1.0, max(0.0, len(text) / 50.0))
    return text.strip(), conf
