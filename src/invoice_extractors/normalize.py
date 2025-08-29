import re
from typing import Optional
from decimal import Decimal, InvalidOperation
from dateutil import parser as dateparser

def validate_invoice_number(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    v = value.strip().upper()
    if len(v) < 3:
        return None
    if not re.search(r"[A-Z]", v):
        return None
    if not re.fullmatch(r"[A-Z0-9]+[\-\/]?[A-Z0-9]*", v):
        return None
    if not re.match(r"(INV|INVOICE|BILL|S|C)?[0-9]{1,6}", v):
        if not re.search(r"\d{3,}", v):
            return None
    return v

def normalize_date(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    try:
        # Remove ordinals like 1st, 2nd, 3rd
        cleaned = re.sub(r'(\d+)(st|nd|rd|th)', r'\1', value, flags=re.IGNORECASE)
        # Replace commas and non-breaking spaces with a single space
        cleaned = re.sub(r'[,\u00A0]+', ' ', cleaned)
        # Normalize multiple spaces to single space
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        dt = dateparser.parse(cleaned, fuzzy=True, dayfirst=False, yearfirst=False)
        if not dt:
            return None
        return dt.strftime("%Y-%m-%d")
    except Exception:
        return None

def normalize_total(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    v = value.strip().replace(" ", "")
    v = re.sub(r"^[^\d-]+", "", v)
    v = v.replace(",", "")
    try:
        dec = Decimal(v)
        if dec < 0 or dec > Decimal("1000000000"):
            return None
        return f"{dec:.2f}"
    except (InvalidOperation, ValueError):
        return None
