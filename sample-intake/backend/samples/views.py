from django.http import JsonResponse
from django.views.decorators.http import require_GET

from . import db

NO_ID = {"_id": 0}  # projection: never expose Mongo's internal ObjectId


def _normalise_id(value):
    """IDs are case-insensitive for the user; stored upper-case."""
    return value.strip().upper() if isinstance(value, str) else ""


@require_GET
def lookup_sample(request, sample_id):
    sample_id = _normalise_id(sample_id)
    sample = db.samples.find_one({"sample_id": sample_id}, NO_ID)
    if sample is None:
        return JsonResponse({"error": "Sample NOT Found", "sample_id": sample_id}, status=404)

    panel = db.panels.find_one({"sample_type": sample["sample_type"]}, NO_ID) or {}
    return JsonResponse({
        "sample_id": sample["sample_id"],
        "name": sample["name"],
        "date_of_birth": sample["date_of_birth"],
        "sample_type": sample["sample_type"],
        "requires_priority": bool(panel.get("requires_priority")),
        "requires_volume": bool(panel.get("requires_volume")),
        "already_submitted": sample["submitted_at"] is not None,
    })