from datetime import date, datetime

PRIORITIES = ("high", "medium", "low")
MAX_NOTES_LENGTH = 1000


def parse_date(value):
    """Strict YYYY-MM-DD -> date, or None if it isn't a real date."""
    if not isinstance(value, str):
        return None
    value = value.strip()
    if len(value) != 10:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def _is_blank(value):
    return value is None or (isinstance(value, str) and value.strip() == "")


def validate_submission(payload, sample, panel, today=None):
    """Returns (cleaned, errors). errors maps field name -> message; empty means valid."""
    today = today or date.today()
    errors = {}
    cleaned = {"collection_date": None, "volume": None, "priority": None, "notes": None}

    # --- collection_date: always required, real date, not in the future, not before birth
    raw_date = payload.get("collection_date")
    if _is_blank(raw_date):
        errors["collection_date"] = "Collection date is required."
    else:
        collection_date = parse_date(raw_date)
        dob = parse_date(sample.get("date_of_birth"))
        if collection_date is None:
            errors["collection_date"] = "Collection date must be a valid date (YYYY-MM-DD)."
        elif collection_date > today:
            errors["collection_date"] = "Collection date cannot be in the future."
        elif dob and collection_date < dob:
            errors["collection_date"] = "Collection date cannot be before the patient's date of birth."
        else:
            cleaned["collection_date"] = collection_date.isoformat()

    # --- priority: required only if the PANEL says so; validated whenever provided
    raw_priority = payload.get("priority")
    if _is_blank(raw_priority):
        if panel.get("requires_priority"):
            errors["priority"] = f"Priority is required for {sample['sample_type']} samples."
    elif not isinstance(raw_priority, str) or raw_priority.strip().lower() not in PRIORITIES:
        errors["priority"] = "Priority must be one of: high, medium, low."
    else:
        cleaned["priority"] = raw_priority.strip().lower()

    # --- volume: required only if the PANEL says so; validated whenever provided
    raw_volume = payload.get("volume")
    if _is_blank(raw_volume):
        if panel.get("requires_volume"):
            errors["volume"] = f"Volume is required for {sample['sample_type']} samples."
    else:
        volume = _parse_positive_int(raw_volume)
        if volume is None:
            errors["volume"] = "Volume must be a positive whole number."
        else:
            cleaned["volume"] = volume

    # --- notes: never required
    raw_notes = payload.get("notes")
    if not _is_blank(raw_notes):
        if not isinstance(raw_notes, str):
            errors["notes"] = "Notes must be text."
        elif len(raw_notes.strip()) > MAX_NOTES_LENGTH:
            errors["notes"] = f"Notes must be at most {MAX_NOTES_LENGTH} characters."
        else:
            cleaned["notes"] = raw_notes.strip()

    return cleaned, errors


def _parse_positive_int(value):
    # bool is a subclass of int in Python, so reject it explicitly (True would become 1).
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        number = value
    elif isinstance(value, str) and value.strip().isdigit():
        number = int(value.strip())
    else:
        return None
    return number if number > 0 else None