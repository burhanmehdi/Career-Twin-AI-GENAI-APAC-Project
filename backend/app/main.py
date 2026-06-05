from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, career, resume
from app.core.config import get_settings
from app.db.session import Base, engine
from app.models import entities  # noqa: F401

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Career Twin AI API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[get_settings().frontend_origin, "http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(resume.router)
app.include_router(career.router)


@app.get("/health")
def health():
    return {"status": "ok", "ai_provider": "gemini" if get_settings().gemini_api_key else "mock"}
