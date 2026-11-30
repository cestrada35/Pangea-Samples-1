<<<<<<< HEAD
<<<<<<< Updated upstream
# Pangea-Samples-1
=======
=======
>>>>>>> temp
# Pangea Sample Intake

Look up a sample, confirm the patient, record collection details, and browse/search samples.
Validation rules vary by sample panel type and are stored in the database, not hardcoded.

**Stack:** Next.js 16 (App Router) · Django 5 (no ORM) · MongoDB via `pymongo`

**Database option used:** a **real local MongoDB instance** (not mongomock, not Atlas), run either
from the official `mongo:7` Docker image (compose file included) or a locally installed `mongod`.

## Setup and run (localhost)

Prerequisites: Python 3.12+, Node 20.9+, and Docker *or* a local MongoDB on `localhost:27017`.

```bash
# 1. MongoDB (pick one)
docker compose up -d --wait              # official mongo:7 image
#   or start your locally installed mongod

# 2. Backend (Terminal 1)
cd backend
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py runserver 8000          # seeds the database automatically on start

# 3. Frontend (Terminal 2)
cd frontend
npm ci
npm run dev                              # http://localhost:3000
```

The browser only talks to Next.js; Next proxies `/api/*` to Django (`frontend/next.config.js`),
so no CORS configuration is needed. Config via environment variables: `MONGO_URI` (default
`mongodb://localhost:27017`), `MONGO_DB_NAME` (default `sample_intake`), and `BACKEND_URL` for the
frontend (default `http://localhost:8000`). Re-seed manually with `python manage.py seed`.

## Test sample IDs

| Panel  | Requires                | Valid sample IDs                    |
|--------|-------------------------|-------------------------------------|
| blood  | priority **and** volume | `BLD-1001`, `BLD-1002`, `BLD-1003`  |
| urine  | volume only             | `URN-2001`, `URN-2002`, `URN-2003`  |
| saliva | priority only           | `SAL-3001`, `SAL-3002`, `SAL-3003`  |

`BLD-1004` already has one submission (demonstrates resubmission and history). IDs are
case-insensitive. Unknown IDs (e.g. `XXX-0000`) return "Sample NOT Found".

## API

| Method & path                 | Purpose                                                              |
|-------------------------------|----------------------------------------------------------------------|
| `GET /api/sample/<sample_id>` | Look up a sample. 200, or 404 `{"error": "Sample NOT Found"}`.       |
| `POST /api/sample/submit`     | Submit collection data. 200 / 400 (field errors) / 409 (duplicate).  |
| `GET /api/samples`            | List. Optional `sample_type` and `search` (matches ID or name).      |
| `GET /api/panels`             | Panel rules (feeds the type filter dropdown).                        |

Validation errors look like `{"errors": {"volume": "Volume is required for blood samples."}}`.

## Design decisions

- **Rules live in the database.** Each `sample_panels` document has `requires_priority` and
  `requires_volume`. Validation reads these flags and never branches on a type name, so a new panel
  type needs only a new document. The lookup response includes the flags so the UI shows the right fields.
- **Resubmission: append-only history.** A second submission for the same sample is added, not
  overwritten. Each sample document has a `submissions` array, and the top-level
  `collection_date`/`volume`/`priority`/`notes` mirror the latest entry (so the list view stays a
  single query). Trade-off: the latest values are stored twice, kept in sync by one atomic update.
- **Duplicate guard.** A submission identical to the *latest* one (after normalisation) is rejected
  with `409`, which protects against double-clicks and retries. Reverting to an earlier value is allowed.
- **Concurrency.** The write is conditional on the history length still matching what was read
  (`{"submissions": {"$size": n}}`), so concurrent requests can't produce duplicate entries or
  colliding submission numbers; the loser re-reads and retries.
- **Dates stored as ISO `YYYY-MM-DD` strings** (date-only values have no timezone to shift).
- **Extra business rules:** collection date can't be in the future or before the patient's birth date.
- **Seed on startup:** `apps.py` seeds when `runserver` starts, so data is always present.

## Tests

```bash
cd backend && python -m unittest samples.test_validation -v   # no Mongo needed
```

## Where things are

- `backend/samples/validation.py`: conditional validation rules
- `backend/samples/views.py`: endpoints, resubmission and duplicate logic
- `backend/samples/seed.py`: panels and sample data
- `backend/samples/db.py`: MongoDB connection and collections
- `frontend/app/page.js`: steps 1 and 2 (lookup/confirm, entry/submit)
<<<<<<< HEAD
- `frontend/app/samples/page.js`: step 3 (list/search)
>>>>>>> Stashed changes
=======
- `frontend/app/samples/page.js`: step 3 (list/search)
>>>>>>> temp
