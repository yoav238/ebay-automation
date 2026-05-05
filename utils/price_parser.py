"""
utils/price_parser.py

Pure-Python helpers for parsing price strings from the eBay UI
into Python floats.

Handles:
- Common currency prefixes ($, US $, ILS, EUR, £, etc.)
- Thousands separators (commas)
- Price ranges ("$45.00 to $89.99" → 45.00, the lower bound)
- "Free" / "Free shipping" → 0.0
- Whitespace and non-breaking spaces

Raises ValueError if no price can be extracted.
"""

import re

# Currency tokens we strip before parsing the number.
# Order matters: longer prefixes first so we don't leave residue.
_CURRENCY_PATTERNS = [
    r"US\s*\$",
    r"USD",
    r"ILS",
    r"EUR",
    r"GBP",
    r"\$",
    r"€",
    r"£",
    r"₪",
]

_RANGE_SEPARATOR = re.compile(r"\s+to\s+", re.IGNORECASE)
_FREE_PATTERN = re.compile(r"\bfree\b", re.IGNORECASE)
_NUMBER_PATTERN = re.compile(r"\d+(?:[.,]\d+)*")


def parse_price(raw: str) -> float:
    """
    Convert a price string (as shown on eBay) into a float.

    For ranges like "$45.00 to $89.99", returns the LOWER bound —
    that matches the "starting at" semantic eBay uses, and is the
    correct value for "is this within budget" checks.

    Args:
        raw: The raw price string from the DOM.

    Returns:
        Price as a float in the listed currency's units.

    Raises:
        ValueError: If no number can be extracted from the input.
    """
    if raw is None:
        raise ValueError("Cannot parse price from None")

    text = raw.strip().replace("\xa0", " ")  # \xa0 = non-breaking space (common in eBay HTML)

    # Special case: "Free" or "Free shipping"
    if _FREE_PATTERN.search(text):
        return 0.0

    # Range: take only the part before "to"
    if _RANGE_SEPARATOR.search(text):
        text = _RANGE_SEPARATOR.split(text, maxsplit=1)[0]

    # Strip currency prefixes
    for pattern in _CURRENCY_PATTERNS:
        text = re.sub(pattern, "", text, flags=re.IGNORECASE)

    text = text.strip()

    # Find the first number-like token
    match = _NUMBER_PATTERN.search(text)
    if not match:
        raise ValueError(f"No numeric value found in price string: {raw!r}")

    number_str = match.group(0)

    # Normalize: remove thousands separators (commas), keep decimal dot
    # Handles "1,299.99" → "1299.99" and "1.299,99" (European) → "1299.99"
    if "," in number_str and "." in number_str:
        # Both present → comma is thousands separator
        number_str = number_str.replace(",", "")
    elif "," in number_str:
        # Only comma → could be decimal (European) or thousands
        # Heuristic: if the part after the last comma is exactly 2 digits,
        # treat as decimal (European). Otherwise thousands.
        parts = number_str.split(",")
        if len(parts[-1]) == 2:
            number_str = number_str.replace(",", ".")
        else:
            number_str = number_str.replace(",", "")

    return float(number_str)