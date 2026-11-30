from . import db

PANELS = [
    {"sample_type": "blood",  "requires_priority": True,  "requires_volume": True},
    {"sample_type": "urine",  "requires_priority": False, "requires_volume": True},
    {"sample_type": "saliva", "requires_priority": True,  "requires_volume": False},
]

def _sample(sample_id, sample_type, name, dob, submissions=None):
    submissions = submissions or []
    latest = submissions[-1] if submissions else {}
    return {
        "sample_id": sample_id, "sample_type": sample_type,
        "name": name, "date_of_birth": dob,
        "collection_date": latest.get("collection_date"), 
        "volume": latest.get("volume"), 
        "priority": latest.get("priority"),
        "notes": latest.get("notes"), 
        "submissions": submissions,
    }

SAMPLES = [
    _sample("BLD-1001", "blood", "Tony Stark", "1985-01-01"),
    _sample("BLD-1002", "blood", "Bruce Banner", "1985-01-02"),
    _sample("BLD-1003", "blood", "Natasha Romanoff", "1985-01-03"),
    _sample("BLD-1004", "blood", "Loki Odinson", "1985-01-04", submissions=[{
        "number": 1, "collection_date":"2026-11-20", "volume": 5, "priority":"high",
        "notes":"Part of first seeded submission", "submitted_at":"2026-11-20T09:00:00+00:00" 
    }]),
    _sample("URN-2001", "urine", "Steve Rogers", "1986-01-01"),
    _sample("URN-2002", "urine", "Thor Odinson", "1986-01-02"),
    _sample("URN-2003", "urine", "Clint Barton", "1986-01-03"),
    _sample("SAL-3001", "saliva", "Nick Fury", "1987-01-01"),
    _sample("SAL-3002", "saliva", "Peter Parker", "1987-01-02"),
    _sample("SAL-3003", "saliva", "Scott Lang", "1987-01-03"),
]

def seed():
    db.panels.delete_many({})
    db.samples.delete_many({})
    db.panels.create_index("sample_type", unique=True)
    db.samples.create_index("sample_id", unique=True)
    db.panels.insert_many([dict(p) for p in PANELS])
    db.samples.insert_many([dict(s) for s in SAMPLES])
    print(f"[seed] {len(PANELS)} panels, {len(SAMPLES)} samples")
