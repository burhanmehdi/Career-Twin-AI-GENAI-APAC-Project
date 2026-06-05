# Architecture

```mermaid
flowchart LR
  U["User"] --> FE["Next.js 15 Frontend"]
  FE --> API["FastAPI Backend"]
  API --> AUTH["JWT Auth"]
  API --> DB["PostgreSQL / Supabase / SQLite Local"]
  API --> PARSER["PDF/DOCX Resume Parser"]
  API --> AI["AI Service Layer"]
  AI --> GEMINI["Gemini Provider"]
  AI --> MOCK["Mock Provider"]
  API --> OUT["Career Score, Role Match, Skill Gap, Roadmap, Resume Review"]
```

The AI service chooses `GeminiProvider` only when `GEMINI_API_KEY` is configured. Otherwise it uses `MockProvider`, so the MVP stays fully functional without external credentials.

## Backend Layers

- `api/routes`: HTTP endpoints and request orchestration.
- `services`: resume parsing, AI provider abstraction, persistence helpers.
- `models`: SQLAlchemy entities.
- `schemas`: Pydantic request/response contracts.
- `core`: settings and security.

## Frontend Layers

- `app`: Next.js routes and layouts.
- `components`: reusable UI, auth, and dashboard modules.
- `lib`: API client and utilities.
- `hooks`: reserved for feature hooks as the app grows.
