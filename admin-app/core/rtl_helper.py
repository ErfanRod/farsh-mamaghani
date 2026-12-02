import sys

PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
ENGLISH_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def normalize_digits(text: str) -> str:
    """Convert Persian/Arabic numerals to ASCII digits for safe numeric parsing."""
    return str(text).translate(ENGLISH_DIGITS).strip()


def to_persian_digits(value) -> str:
    """Convert ASCII digits to Persian numerals for display."""
    return str(value).translate(PERSIAN_DIGITS)


def format_toman(amount: int, include_unit: bool = True) -> str:
    """Format an integer Toman price with thousands separators."""
    sign = "-" if amount < 0 else ""
    formatted = f"{abs(int(amount)):,}"
    result = f"{sign}{formatted}"
    if include_unit:
        return f"{result} تومان"
    return result


def format_signed_diff(diff: int) -> str:
    """Format a price difference with explicit +/- sign."""
    if diff > 0:
        return f"+{diff:,}"
    if diff < 0:
        return f"-{abs(diff):,}"
    return "0"


def get_ui_font(size: int = 13, weight: str = "normal") -> tuple:
    """Select an authentic Persian-capable font on Windows and fallbacks elsewhere."""
    family = "Tahoma" if sys.platform.startswith("win") else "DejaVu Sans"
    return (family, size, weight)