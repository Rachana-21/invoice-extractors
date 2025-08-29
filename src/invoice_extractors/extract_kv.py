import re
from typing import Dict, List
from .normalize import validate_invoice_number, normalize_date, normalize_total

# --- Flexible regex patterns for structured fields ---
INVOICE_NUMBER_PATTERNS = [
    r"invoice\s*number[:\-]?\s*([A-Za-z0-9\-\/]+)",
    r"invoice\s*no[:\-]?\s*([A-Za-z0-9\-\/]+)",
    r"inv\s*#?\s*([A-Za-z0-9\-\/]+)",
    r"bill\s*no[:\-]?\s*([A-Za-z0-9\-\/]+)",
    r"\bIN\s*[:\-]?\s*([A-Za-z0-9\-\/]+)",
    r"\b([A-Z]{1,3}-?[0-9]{1,6})\b",  # fallback for short codes like INV-0001
]

# Improved date patterns for scanned PDFs
DATE_PATTERNS = [
    r"(?:invoice\s*date|dated?|date)[:\-]?\s*([0-9]{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]{3,9}\s+[0-9]{4})",
    r"(?:invoice\s*date|dated?|date)[:\-]?\s*([0-9]{1,2}[\/\-\s\.][0-9]{1,2}[\/\-\s\.][0-9]{2,4})",
    r"(?:invoice\s*date|dated?|date)[:\-]?\s*([0-9]{4}[\/\-\s\.][0-9]{1,2}[\/\-\s\.][0-9]{1,2})",
    r"\b(\d{1,2}\s+[A-Za-z]{3,9}\s+[0-9]{4})\b",
]

TOTAL_PATTERNS = [
    r"(?:total\s*amount|grand\s*total|amount\s*due|total\s*sales\s*value|balance\s*due)[:\-]?\s*([\$€£]?\s*[0-9,]+\.\d{2})",
    r"(?:total|grand\s*total|net\s*amount)[:\-]?\s*([\$€£]?\s*[0-9]{1,3}(?:,[0-9]{2,3})+(?:\.\d{1,2})?)",
    r"\bTOTAL[:\-]?\s*([\$€£]?\s*[0-9,]+\.\d{2})",
]

def _search_all(patterns: List[str], text: str) -> List[str]:
    matches = []
    for pat in patterns:
        matches.extend([m.strip() for m in re.findall(pat, text, re.IGNORECASE)])
    return matches

def extract_key_values(text: str) -> Dict[str, str]:
    extracted = {}

    invoice_candidates = _search_all(INVOICE_NUMBER_PATTERNS, text)
    date_candidates = _search_all(DATE_PATTERNS, text)
    total_candidates = _search_all(TOTAL_PATTERNS, text)

    invoice_number = next((validate_invoice_number(c) for c in invoice_candidates if validate_invoice_number(c)), None)
    date = next((normalize_date(c) for c in date_candidates if normalize_date(c)), None)
    total = next((normalize_total(c) for c in total_candidates if normalize_total(c)), None)

    if invoice_number:
        extracted["invoice_number"] = invoice_number
    if date:
        extracted["date"] = date
    if total:
        extracted["total"] = total

    return extracted
