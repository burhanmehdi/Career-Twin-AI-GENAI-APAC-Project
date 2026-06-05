# Career Twin AI Backend

FastAPI service for authentication, resume parsing, Career Twin scoring, role matching, skill gaps, roadmaps, and resume reviews.

## Run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

## Seed

```bash
python seed.py
```

Demo account: `demo@careertwin.ai` / `Password123`

## Tests

```bash
pytest
```
