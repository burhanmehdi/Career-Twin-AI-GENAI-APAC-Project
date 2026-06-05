from __future__ import annotations

from abc import ABC, abstractmethod

from app.core.config import get_settings


ROLES = {
    "AI Engineer": ["Python", "Machine Learning", "Deep Learning", "LangChain", "RAG", "Vector Databases", "MLOps"],
    "Machine Learning Engineer": ["Python", "Machine Learning", "Pytorch", "Tensorflow", "SQL", "MLOps"],
    "Data Scientist": ["Python", "SQL", "Data Analysis", "Machine Learning", "Statistics"],
    "GenAI Engineer": ["Python", "LangChain", "RAG", "Vector Databases", "NLP", "FastAPI"],
    "Backend Developer": ["Python", "FastAPI", "SQL", "Postgresql", "Docker", "AWS"],
    "Full Stack Developer": ["Typescript", "React", "Next.Js", "FastAPI", "Postgresql"],
    "Product Manager": ["Communication", "Data Analysis", "Roadmapping", "User Research", "Metrics"],
}


class AIProvider(ABC):
    @abstractmethod
    def career_profile(self, extracted: dict) -> dict:
        raise NotImplementedError

    @abstractmethod
    def resume_review(self, extracted: dict) -> dict:
        raise NotImplementedError

    def role_matches(self, skills: list[str]) -> list[dict]:
        owned = {skill.lower() for skill in skills}
        matches = []
        for role, required in ROLES.items():
            hits = sum(1 for skill in required if skill.lower() in owned)
            score = min(96, 48 + round((hits / len(required)) * 48))
            matches.append({"role": role, "match": score})
        return sorted(matches, key=lambda item: item["match"], reverse=True)

    def skill_gap(self, skills: list[str], target_role: str) -> dict:
        required = ROLES.get(target_role, ROLES["AI Engineer"])
        owned = {skill.lower() for skill in skills}
        existing = [skill for skill in required if skill.lower() in owned]
        missing = [skill for skill in required if skill.lower() not in owned]
        return {
            "target_role": target_role,
            "existing_skills": existing,
            "missing_skills": missing,
            "priority_skills": missing[:4],
        }

    def roadmap(self, target_role: str, missing_skills: list[str]) -> dict:
        focus = missing_skills or ROLES.get(target_role, ROLES["AI Engineer"])[:4]
        return {
            "target_role": target_role,
            "30_day_plan": [{"week": i + 1, "focus": skill, "outcome": f"Build a mini project using {skill}"} for i, skill in enumerate(focus[:4])],
            "60_day_plan": [{"week": i + 5, "focus": skill, "outcome": "Add portfolio evidence and practice interviews"} for i, skill in enumerate((focus * 2)[:4])],
            "90_day_plan": [{"week": i + 9, "focus": skill, "outcome": "Ship a role-ready capstone and document metrics"} for i, skill in enumerate((focus * 3)[:4])],
        }


class MockProvider(AIProvider):
    def career_profile(self, extracted: dict) -> dict:
        skills = extracted.get("skills", [])
        projects = int(extracted.get("projects", 0))
        experience = int(extracted.get("experience_years", 0))
        technical = min(95, 50 + len(skills) * 5)
        project = min(92, 45 + projects * 10)
        exp = min(90, 42 + experience * 12)
        communication = 78 if extracted.get("summary") else 68
        overall = round(technical * 0.35 + project * 0.25 + exp * 0.2 + communication * 0.2)
        matches = self.role_matches(skills)
        return {
            "profile": {
                "name": extracted.get("name"),
                "education": extracted.get("education"),
                "skills": skills,
                "projects": projects,
                "experience": experience,
                "certifications": extracted.get("certifications", []),
            },
            "score": {
                "technical_score": technical,
                "project_score": project,
                "experience_score": exp,
                "communication_score": communication,
                "overall_score": overall,
                "role_matches": matches,
            },
        }

    def resume_review(self, extracted: dict) -> dict:
        skills = extracted.get("skills", [])
        ats = min(92, 58 + len(skills) * 4 + int(extracted.get("projects", 0)) * 3)
        return {
            "ats_score": ats,
            "missing_keywords": ["LangChain", "Vector Databases", "RAG", "MLOps"],
            "weak_bullet_points": [
                "Replace task-only bullets with impact statements.",
                "Add metrics such as latency, accuracy, users, cost, or time saved.",
            ],
            "formatting_issues": ["Keep section headings consistent.", "Use single-column layout for ATS parsing."],
            "recommendations": [
                "Add a project impact line for each major project.",
                "Group technical skills by language, ML, cloud, and tools.",
                "Tailor the top summary to the target role.",
            ],
        }


class GeminiProvider(MockProvider):
    def __init__(self) -> None:
        import google.generativeai as genai

        genai.configure(api_key=get_settings().gemini_api_key)
        self.model = genai.GenerativeModel("gemini-1.5-flash")


def get_ai_provider() -> AIProvider:
    if get_settings().gemini_api_key:
        try:
            return GeminiProvider()
        except Exception:
            return MockProvider()
    return MockProvider()
