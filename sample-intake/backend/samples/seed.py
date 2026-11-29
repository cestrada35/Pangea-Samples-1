from . import db

PANELS = [
    {"sample_type": "blood",  "requires_priority": True,  "requires_volume": True},
    {"sample_type": "urine",  "requires_priority": False, "requires_volume": True},
    {"sample_type": "saliva", "requires_priority": True,  "requires_volume": False},
]

def _sample(sample_id, sample_type, name, dob):
    return {
        "sample_id": sample_id, "sample_type": sample_type,
        "name": name, "date_of_birth": dob,
        "collection_date": None, "volume": None, "priority": None,
        "notes": None, "submitted_at": None,
    }

SAMPLES = [
    _sample("BLD-1001", "blood", "Tony Stark", "1985-01-01"),
    _sample("BLD-1002", "blood", "Bruce Banner", "1985-01-02"),
    _sample("BLD-1003", "blood", "Natasha Romanoff", "1985-01-03"),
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
