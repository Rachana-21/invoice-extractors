from __future__ import annotations

import re
from typing import Optional
from decimal import Decimal, InvalidOperation
from dateutil import parser as dateparser


COMPANY_SUFFIX_RE = re.compile(r"\b(inc\.?|llc|ltd\.?|pvt\.?\s*ltd\.?|private\s+limited|gmbh|s\.a\.|sarl|bv|oy|ab|spa|plc)\b", re.IGNORECASE)
CONTACT_NOISE_RE = re.compile(r"(EORI|GST|VAT|CIN|PAN|www\.|http|@|phone|tel\.?|fax)\s*[:#-]?", re.IGNORECASE)
MULTISPACE_RE = re.compile(r"\s+")


def validate_invoice_number(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    v = value.strip().upper()
    if not (3 <= len(v) <= 32):
        return None
    if not re.fullmatch(r"[A-Z0-9-]+", v):
        return None
    return v


def normalize_date(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    try:
        dt = dateparser.parse(value, fuzzy=True, dayfirst=False, yearfirst=False)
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


def clean_vendor(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    v = MULTISPACE_RE.sub(" ", value).strip()
    # Remove obvious noise tokens at ends
    v = CONTACT_NOISE_RE.sub("", v).strip()
    # Drop trailing IDs
    v = re.sub(r"\b(ID|No\.|Number)[:#-]?\s*[A-Z0-9-]+$", "", v, flags=re.IGNORECASE).strip()
    # If the line contains a company suffix, keep it as higher priority
    if COMPANY_SUFFIX_RE.search(v):
        return v
    # If too short or still looks like a contact line, drop
    if len(v) < 3 or re.search(r"\d{5,}", v):
        return None
    return v
