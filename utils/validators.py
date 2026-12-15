"""Input validation helpers. Each returns a cleaned value or raises ValueError."""
from datetime import datetime


def validate_text(value, field_name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} cannot be empty")
    return value.strip()


def validate_date(value, field_name="date"):
    try:
        # strptime rejects fake dates like 2026-13-45
        parsed = datetime.strptime(value, "%Y-%m-%d")
    except (ValueError, TypeError):
        raise ValueError(
            f"{field_name} must be a real date in YYYY-MM-DD format, got {value!r}"
        )
    return parsed.date().isoformat()  # normalises 2026-1-5 -> 2026-01-05


def validate_priority(value):
    # bool is a subclass of int in Python, so True would pass without this check
    if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 5:
        raise ValueError(f"priority must be an integer from 1 to 5, got {value!r}")
    return value
