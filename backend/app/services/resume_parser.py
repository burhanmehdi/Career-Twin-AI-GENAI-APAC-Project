from io import BytesIO
from pathlib import Path
import re

from docx import Document
from pypdf import PdfReader


SKILL_KEYWORDS = [
    "python", "typescript", "javascript", "react", "next.js", "fastapi", "sql", "postgresql",
    "machine learning", "deep learning", "tensorflow", "pytorch", "nlp", "langchain",
    "rag", "vector databases", "docker", "aws", "git", "data analysis", "mlops",
]


def extract_text(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages).strip()
    if suffix == ".docx":
        doc = Document(BytesIO(content))
        return "\n".join(p.text for p in doc.paragraphs).strip()
    raise ValueError("Only PDF and DOCX resumes are supported.")


def structure_resume(text: str) -> dict:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    lowered = text.lower()
    skills = sorted({skill.title() if skill != "rag" else "RAG" for skill in SKILL_KEYWORDS if skill in lowered})
    projects = len(re.findall(r"\b(project|built|developed|implemented)\b", lowered))
    years = re.findall(r"(\d+)\+?\s*(?:years?|yrs?)", lowered)
    experience_years = max([int(year) for year in years], default=0)
    certifications = [line for line in lines if "certif" in line.lower()][:5]
    education_line = next((line for line in lines if re.search(r"\b(b\.?e|btech|mtech|degree|university|college|bachelor|master)\b", line, re.I)), "")
    name = lines[0] if lines else "Career Twin User"
    return {
        "name": name[:120],
        "education": education_line,
        "skills": skills or ["Python", "SQL", "Communication"],
        "experience_years": experience_years,
        "projects": max(projects, 1 if "project" in lowered else 0),
        "certifications": certifications,
        "summary": text[:1200],
    }
