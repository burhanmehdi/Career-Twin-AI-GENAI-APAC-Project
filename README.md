# Career Twin AI

Career Twin AI is a complete MVP that helps students and job seekers upload a resume, generate a Career Twin profile, calculate a career score, match target roles, detect skill gaps, create learning roadmaps, review resumes, and save progress.

## Stack

- Frontend: Next.js 15, TypeScript, Tailwind CSS, shadcn-style UI primitives, React Query, Recharts
- Backend: FastAPI, Python, Pydantic, SQLAlchemy
- Database: PostgreSQL/Supabase support, SQLite default for local development
- Auth: JWT email/password authentication
- AI: Gemini integration with safe mock fallback

## Folder Structure

```text
career-twin-ai/
  frontend/
  backend/
  docs/
  README.md
  .env.example
```

## Quick Start

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python seed.py
uvicorn app.main:app --reload
```

API: `http://localhost:8000`

### Frontend

```bash
cd frontend
npm install
copy .env.example .env.local
npm run dev
```

App: `http://localhost:3000`

Demo account after seeding: `demo@careertwin.ai` / `Password123`

## Environment Variables

Backend:

```env
DATABASE_URL=sqlite:///./career_twin.db
JWT_SECRET=change-this-secret
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080
GEMINI_API_KEY=
FRONTEND_ORIGIN=http://localhost:3000
```

Frontend:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Database Setup

Local development works with SQLite by default. For Supabase or PostgreSQL, set:

```env
DATABASE_URL=postgresql+psycopg://postgres:password@host:5432/postgres
```

The app creates tables at startup for local MVP ergonomics. Alembic migration scaffolding is included in `backend/alembic`.

## API Endpoints

- `POST /auth/register`
- `POST /auth/login`
- `POST /resume/upload`
- `POST /career/generate`
- `GET /career/profile`
- `POST /career/role-match`
- `POST /career/skill-gap`
- `POST /career/roadmap`
- `POST /career/review`
- `GET /career/dashboard`

## Deployment

Frontend on Vercel:

- Root directory: `frontend`
- Build command: `npm run build`
- Output: Next.js default
- Set `NEXT_PUBLIC_API_URL` to the backend URL

Backend on Render/Railway:

- Root directory: `backend`
- Install command: `pip install -r requirements.txt`
- Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Set `DATABASE_URL`, `JWT_SECRET`, `FRONTEND_ORIGIN`, and optional `GEMINI_API_KEY`

## Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
