from app.logger import logger
from app.config import settings
from PIL import Image
import pytesseract
from pdf2image import convert_from_path
from pathlib import Path
import re
from typing import Dict, Any

TESSERACT_CMD = settings.TESSERACT_CMD
pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

# Basic regex patterns for information extraction
INVOICE_NUMBER_PATTERNS = [r"Invoice\s*#?:?\s*(\S+)", r"Inv(?:oice)?\s*No\.?\s*[:#]?\s*(\S+)"]
DATE_PATTERNS = [r"(\d{4}-\d{2}-\d{2})", r"(\d{2}/\d{2}/\d{4})", r"(\d{2}\.\d{2}\.\d{4})"]
AMOUNT_PATTERNS = [r"Total\s*[:\-]?\s*\$?([0-9,.]+)", r"Amount\s*Due\s*[:\-]?\s*\$?([0-9,.]+)", r"\$([0-9,.]+)\s*Total"]
VENDOR_PATTERNS = [r"From\s*[:\-]?\s*(.+)", r"Vendor\s*[:\-]?\s*(.+)"]


def image_to_text(image_path: Path) -> str:
    logger.debug("Running OCR on image: %s", image_path)
    text = ""
    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img)
    except Exception as e:
        logger.exception("OCR failed for image %s: %s", image_path, e)
    return text


def pdf_to_text(pdf_path: Path) -> str:
    logger.debug("Converting PDF to images: %s", pdf_path)
    texts = []
    try:
        pages = convert_from_path(str(pdf_path))
        for p in pages:
            texts.append(pytesseract.image_to_string(p))
    except Exception as e:
        logger.exception("PDF OCR failed for %s: %s", pdf_path, e)
    return "\n".join(texts)


def find_first(patterns, text):
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return None


def parse_amount(raw: str) -> float | None:
    if not raw:
        return None
    try:
        cleaned = raw.replace(',', '').replace('$', '')
        return float(cleaned)
    except Exception:
        return None


def extract_fields(file_path: Path) -> Dict[str, Any]:
    text = ""
    if file_path.suffix.lower() in [".pdf"]:
        text = pdf_to_text(file_path)
    else:
        text = image_to_text(file_path)

    logger.debug("OCR text length: %s", len(text))

    invoice_no = find_first(INVOICE_NUMBER_PATTERNS, text)
    vendor = find_first(VENDOR_PATTERNS, text)
    # dates - naive capture
    invoice_date = find_first(DATE_PATTERNS, text)
    due_date = None
    total_raw = find_first(AMOUNT_PATTERNS, text)

    # fallback strategies
    if not invoice_no:
        # try to find a pattern like INV12345
        m = re.search(r"(INV\d{3,})", text, re.IGNORECASE)
        if m:
            invoice_no = m.group(1)

    amount = parse_amount(total_raw)

    return {
        "invoice_number": invoice_no,
        "vendor_name": vendor,
        "invoice_date_raw": invoice_date,
        "due_date_raw": due_date,
        "total_amount": amount,
        "raw_text": text[:10000],
    }
