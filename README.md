# Longevity OS

A personal health API built on Medicine 3.0 principles. Track biomarkers against longevity-optimized reference values, manage preventive care schedules, and build a longitudinal picture of your health over time.

Built with FastAPI, PostgreSQL, and SQLAlchemy. Inspired by Peter Attia's *Outlive*.

---

## What it does

**Biomarker tracking** — Record blood test results and see them evaluated against longevity-optimized targets (not just standard lab ranges). Track ApoB, HbA1c, hs-CRP, fasting insulin, Lp(a), IGF-1, ferritin, Vitamin D, and more.

**Preventive care scheduling** — Get a personalized list of overdue and upcoming screenings based on your age and sex. Intervals sourced from USPSTF, STIKO, ESC, and Attia's clinical protocols.

**Check-in logging** — Record when you completed a screening or check-up. The reminder engine updates automatically.

---

## Tech stack

| Layer | Choice |
|-------|--------|
| Framework | FastAPI |
| Database | PostgreSQL + SQLAlchemy (async) |
| Auth | JWT (python-jose + passlib/bcrypt) |
| Runtime | Python 3.11+ |
| Migrations | Alembic |

---

## Getting started

### Prerequisites

- Python 3.11+
- PostgreSQL running locally

### Setup

```bash
git clone https://github.com/YOUR_USERNAME/longevity-os.git
cd longevity-os

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
# Edit .env — set DATABASE_URL and SECRET_KEY
```

### Run

```bash
uvicorn src.api.main:app --reload
```

The API will be available at `http://localhost:8000`.  
Interactive docs: `http://localhost:8000/docs`

The database tables are created automatically on first startup.

---

## API overview

```
POST   /api/v1/auth/register       Register a new user
POST   /api/v1/auth/login          Get access token
GET    /api/v1/auth/me             Current user profile

GET    /api/v1/biomarkers/catalog  All supported biomarkers with optimal ranges
POST   /api/v1/biomarkers          Add a biomarker entry
GET    /api/v1/biomarkers          Full entry history (filterable by key)
GET    /api/v1/biomarkers/summary  Latest value per biomarker
DELETE /api/v1/biomarkers/{id}     Delete an entry

GET    /api/v1/tracking/due        Personalized due/overdue care reminders
POST   /api/v1/tracking/log        Mark a check as completed
GET    /api/v1/tracking/history    Full log of completed checks
DELETE /api/v1/tracking/log/{id}   Delete a log entry
```

---

## Project structure

```
src/
├── api/
│   └── main.py               Application entry point, router registration
├── core/
│   ├── biomarkers.py         Biomarker catalog with longevity-optimized ranges
│   └── tracking.py           Preventive care engine (USPSTF, STIKO, Attia)
├── db/
│   ├── models.py             SQLAlchemy models (User, BiomarkerEntry, PreventiveCheckLog)
│   └── session.py            Async database session
├── modules/
│   ├── auth/                 Registration, login, JWT, current user dependency
│   ├── biomarker/            CRUD endpoints + status evaluation
│   └── tracking/             Reminder endpoints + check-in logging
└── utils/
    └── config.py             Settings from environment variables
```

---

## Roadmap

- [x] Phase 1 — Foundation: auth, biomarker CRUD, preventive care scheduling
- [ ] Phase 2 — Coaching engine: evidence-graded recommendations per biomarker
- [ ] Phase 3 — PDF parsing: auto-extract blood test values from lab PDFs
- [ ] Phase 4 — Physician sharing: consent-based data export for doctor appointments

---

## Scientific references

| Source | Used for |
|--------|----------|
| Peter Attia — *Outlive* (2023) | Biomarker targets, care protocols |
| ESC Guidelines 2021 | Cardiovascular markers |
| ADA Standards of Care 2024 | Metabolic markers |
| USPSTF Guidelines | Screening intervals |
| Matthew Walker — *Why We Sleep* | Sleep protocols (Phase 2) |

---

## Disclaimer

Longevity OS is a personal health tracking tool, not a medical device. It does not provide diagnoses or replace professional medical advice. Always consult a physician before making health decisions.

---

## License

MIT
