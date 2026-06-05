from app.core.security import hash_password
from app.db.session import Base, SessionLocal, engine
from app.models import CareerProfile, CareerScore, Resume, User
from app.services.ai_provider import MockProvider
from app.services.resume_parser import structure_resume

SAMPLE_RESUME = """
Burhan Student
B.E AIML, City Engineering College
Skills: Python, Machine Learning, SQL, FastAPI, React, Git, Data Analysis
Projects: Built a resume classifier, implemented a movie recommender, developed a FastAPI chatbot
Experience: 1 year internship building ML dashboards
Certification: Machine Learning Specialization
"""


def main() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == "demo@careertwin.ai").first()
        if not user:
            user = User(email="demo@careertwin.ai", full_name="Demo Student", hashed_password=hash_password("Password123"))
            db.add(user)
            db.commit()
            db.refresh(user)
        extracted = structure_resume(SAMPLE_RESUME)
        resume = Resume(user_id=user.id, filename="sample_resume.docx", content_text=SAMPLE_RESUME, extracted=extracted)
        result = MockProvider().career_profile(extracted)
        db.add_all([
            resume,
            CareerProfile(user_id=user.id, profile=result["profile"]),
            CareerScore(user_id=user.id, **result["score"]),
        ])
        db.commit()
        print("Seeded demo@careertwin.ai / Password123")
    finally:
        db.close()


if __name__ == "__main__":
    main()
