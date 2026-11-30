from django.http import JsonResponse
import json
from datetime import datetime, timezone
from django.views.decorators.http import require_GET, require_POST
from .validation import validate_submission
import re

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
        "submission_count": len(sample["submissions"]),
    })

FIELDS = ("collection_date", "volume", "priority", "notes")
MAX_ATTEMPTS = 3


def _json_body(request):
    try:
        data = json.loads(request.body or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None
    return data if isinstance(data, dict) else None


def _is_duplicate(history, cleaned):
    """True if `cleaned` matches the most recent submission on every field."""
    return bool(history) and all(history[-1].get(f) == cleaned[f] for f in FIELDS)


@require_POST
def submit_sample(request):
    payload = _json_body(request)
    if payload is None:
        return JsonResponse({"error": "Request body must be a JSON object."}, status=400)

    sample_id = _normalise_id(payload.get("sample_id"))
    if not sample_id:
        return JsonResponse({"errors": {"sample_id": "Sample ID is required."}}, status=400)

    for _ in range(MAX_ATTEMPTS):
        sample = db.samples.find_one({"sample_id": sample_id}, NO_ID)
        if sample is None:
            return JsonResponse({"errors": {"sample_id": "Sample NOT Found"}}, status=400)

        # Rules come from the panel document, not from hardcoded sample types.
        panel = db.panels.find_one({"sample_type": sample["sample_type"]}, NO_ID)
        if panel is None:
            return JsonResponse(
                {"error": f"No panel configured for sample type '{sample['sample_type']}'."}, status=500
            )

        cleaned, errors = validate_submission(payload, sample, panel)
        if errors:
            return JsonResponse({"errors": errors}, status=400)

        history = sample["submissions"]
        if _is_duplicate(history, cleaned):
            return JsonResponse(
                {"error": f"Identical to submission #{history[-1]['number']}; nothing was added."},
                status=409,
            )

        number = len(history) + 1
        entry = {"number": number, **cleaned, "submitted_at": datetime.now(timezone.utc).isoformat()}

        # Optimistic concurrency: only write if nobody has added a submission since we read.
        result = db.samples.update_one(
            {"sample_id": sample_id, "submissions": {"$size": len(history)}},
            {"$set": cleaned, "$push": {"submissions": entry}},
        )
        if result.matched_count == 1:
            updated = db.samples.find_one({"sample_id": sample_id}, NO_ID)
            return JsonResponse({
                "message": f"Submission #{number} added for {sample_id}.",
                "submission_number": number,
                "resubmission": number > 1,
                "sample": updated,
            })
        # else: lost a race, loop to re-read and re-check against the new latest

    return JsonResponse({"error": "Sample was modified by another request; please retry."}, status=409)

@require_GET
def list_samples(request):
    query = {}

    sample_type = request.GET.get("sample_type", "").strip()
    if sample_type:
        query["sample_type"] = sample_type

    search = request.GET.get("search", "").strip()
    if search:
        # re.escape: treat user input as literal text, not a regex.
        pattern = {"$regex": re.escape(search), "$options": "i"}
        query["$or"] = [{"sample_id": pattern}, {"name": pattern}]

    results = list(db.samples.find(query, NO_ID).sort("sample_id", 1))
    return JsonResponse({"count": len(results), "samples": results})


@require_GET
def list_panels(request):
    return JsonResponse({"panels": list(db.panels.find({}, NO_ID).sort("sample_type", 1))})