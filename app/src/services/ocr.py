from typing import Tuple
from PIL import Image
import pytesseract


def ocr_image(path: str) -> Tuple[str, float]:
    """Run OCR on image and return recognized text and a naive confidence score (0-1).

    Note: pytesseract does not return confidence reliably for all languages; we use
    a simple heuristic (length of text) as placeholder.
    """
    img = Image.open(path)
    text = pytesseract.image_to_string(img, lang='chi_sim+eng')
    # naive confidence: longer text => more confident (placeholder)
    conf = min(1.0, max(0.0, len(text) / 50.0))
    return text.strip(), conf
