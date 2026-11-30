import unittest
from datetime import date

from .validation import validate_submission

TODAY = date(2026, 11, 25)  # Hard-coding this for tests
BLOOD  = {"sample_type": "blood",  "requires_priority": True,  "requires_volume": True}
URINE  = {"sample_type": "urine",  "requires_priority": False, "requires_volume": True}
SALIVA = {"sample_type": "saliva", "requires_priority": True,  "requires_volume": False}


def check(panel, payload):
    sample = {"sample_type": panel["sample_type"], "date_of_birth": "1985-01-01"}
    return validate_submission(payload, sample, panel, today=TODAY)


class ValidationTests(unittest.TestCase):
    def test_valid_blood(self):
        cleaned, errors = check(BLOOD, {"collection_date": "2026-11-20", "volume": 5, "priority": "High"})
        self.assertEqual(errors, {})
        self.assertEqual(cleaned["priority"], "high")   # normalised to lower-case

    def test_blood_requires_priority_and_volume(self):
        _, errors = check(BLOOD, {"collection_date": "2026-11-20"})
        self.assertEqual(set(errors), {"priority", "volume"})

    def test_urine_requires_only_volume(self):
        _, errors = check(URINE, {"collection_date": "2026-11-20"})
        self.assertEqual(set(errors), {"volume"})

    def test_saliva_requires_only_priority(self):
        _, errors = check(SALIVA, {"collection_date": "2026-11-20"})
        self.assertEqual(set(errors), {"priority"})

    def test_notes_never_required(self):
        _, errors = check(SALIVA, {"collection_date": "2026-11-20", "priority": "low"})
        self.assertEqual(errors, {})

    def test_collection_date_required_and_valid(self):
        self.assertIn("collection_date", check(URINE, {"volume": 1})[1])
        self.assertIn("collection_date", check(URINE, {"collection_date": "2026-02-30", "volume": 1})[1])
        self.assertIn("collection_date", check(URINE, {"collection_date": "yesterday", "volume": 1})[1])

    def test_collection_date_not_future_or_before_birth(self):
        self.assertIn("collection_date", check(URINE, {"collection_date": "2026-12-31", "volume": 1})[1])
        self.assertIn("collection_date", check(URINE, {"collection_date": "1984-01-02", "volume": 1})[1])

    def test_bad_priority_and_volume_values(self):
        _, errors = check(BLOOD, {"collection_date": "2026-11-20", "priority": "urgent", "volume": 0})
        self.assertEqual(set(errors), {"priority", "volume"})
        for bad in (True, 2.5, "abc", -3, "1.5"):
            _, errors = check(URINE, {"collection_date": "2026-11-20", "volume": bad})
            self.assertIn("volume", errors, f"{bad!r} should be rejected")


if __name__ == "__main__":
    unittest.main()