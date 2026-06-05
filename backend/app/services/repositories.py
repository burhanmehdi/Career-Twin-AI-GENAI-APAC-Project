from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ActivityLog, CareerProfile, CareerScore, Resume, ResumeReview, Roadmap, SkillGap, User


def latest(db: Session, model, user_id: int):
    return db.scalars(select(model).where(model.user_id == user_id).order_by(model.created_at.desc())).first()


def log_activity(db: Session, user_id: int, action: str, details: dict | None = None) -> None:
    db.add(ActivityLog(user_id=user_id, action=action, details=details or {}))


def user_by_email(db: Session, email: str) -> User | None:
    return db.scalars(select(User).where(User.email == email.lower())).first()
