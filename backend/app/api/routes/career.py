from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.db.session import get_db
from app.models import ActivityLog, CareerProfile, CareerScore, Resume, ResumeReview, Roadmap, SkillGap, User
from app.schemas.career import DashboardResponse, TargetRoleRequest
from app.services.ai_provider import get_ai_provider
from app.services.repositories import latest, log_activity

router = APIRouter(prefix="/career", tags=["career"])


def _latest_resume(db: Session, user_id: int) -> Resume:
    resume = latest(db, Resume, user_id)
    if not resume:
        raise HTTPException(status_code=404, detail="Upload a resume first.")
    return resume


@router.post("/generate")
def generate_career(db: Session = Depends(get_db), user: User = Depends(current_user)):
    resume = _latest_resume(db, user.id)
    result = get_ai_provider().career_profile(resume.extracted)
    profile = CareerProfile(user_id=user.id, resume_id=resume.id, profile=result["profile"])
    score_data = result["score"]
    score = CareerScore(user_id=user.id, **score_data)
    db.add_all([profile, score])
    log_activity(db, user.id, "career_profile_generated", {"overall_score": score_data["overall_score"]})
    db.commit()
    return {"profile": result["profile"], "score": score_data}


@router.get("/profile")
def get_profile(db: Session = Depends(get_db), user: User = Depends(current_user)):
    profile = latest(db, CareerProfile, user.id)
    score = latest(db, CareerScore, user.id)
    return {"profile": profile.profile if profile else None, "score": score.__dict__ if score else None}


@router.post("/role-match")
def role_match(db: Session = Depends(get_db), user: User = Depends(current_user)):
    resume = _latest_resume(db, user.id)
    matches = get_ai_provider().role_matches(resume.extracted.get("skills", []))
    log_activity(db, user.id, "role_match_calculated", {"top_role": matches[0]["role"]})
    db.commit()
    return {"role_matches": matches}


@router.post("/skill-gap")
def skill_gap(payload: TargetRoleRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    resume = _latest_resume(db, user.id)
    gap = get_ai_provider().skill_gap(resume.extracted.get("skills", []), payload.target_role)
    db.add(SkillGap(user_id=user.id, target_role=payload.target_role, gap=gap))
    log_activity(db, user.id, "skill_gap_generated", {"target_role": payload.target_role})
    db.commit()
    return gap


@router.post("/roadmap")
def roadmap(payload: TargetRoleRequest, db: Session = Depends(get_db), user: User = Depends(current_user)):
    gap = latest(db, SkillGap, user.id)
    missing = gap.gap.get("missing_skills", []) if gap and gap.target_role == payload.target_role else []
    plan = get_ai_provider().roadmap(payload.target_role, missing)
    db.add(Roadmap(user_id=user.id, target_role=payload.target_role, plan=plan))
    log_activity(db, user.id, "roadmap_generated", {"target_role": payload.target_role})
    db.commit()
    return plan


@router.post("/review")
def review_resume(db: Session = Depends(get_db), user: User = Depends(current_user)):
    resume = _latest_resume(db, user.id)
    review = get_ai_provider().resume_review(resume.extracted)
    db.add(ResumeReview(user_id=user.id, review=review))
    log_activity(db, user.id, "resume_review_generated", {"ats_score": review["ats_score"]})
    db.commit()
    return review


@router.get("/dashboard", response_model=DashboardResponse)
def dashboard(db: Session = Depends(get_db), user: User = Depends(current_user)):
    profile = latest(db, CareerProfile, user.id)
    score = latest(db, CareerScore, user.id)
    gap = latest(db, SkillGap, user.id)
    roadmap_item = latest(db, Roadmap, user.id)
    review = latest(db, ResumeReview, user.id)
    activity = db.scalars(select(ActivityLog).where(ActivityLog.user_id == user.id).order_by(ActivityLog.created_at.desc()).limit(8)).all()
    return {
        "profile": profile.profile if profile else None,
        "score": {
            "technical_score": score.technical_score,
            "project_score": score.project_score,
            "experience_score": score.experience_score,
            "communication_score": score.communication_score,
            "overall_score": score.overall_score,
        } if score else None,
        "role_matches": score.role_matches if score else [],
        "latest_skill_gap": gap.gap if gap else None,
        "latest_roadmap": roadmap_item.plan if roadmap_item else None,
        "latest_resume_review": review.review if review else None,
        "recent_activity": [{"action": item.action, "details": item.details, "created_at": item.created_at.isoformat()} for item in activity],
    }
