from pydantic import BaseModel


class TargetRoleRequest(BaseModel):
    target_role: str


class DashboardResponse(BaseModel):
    profile: dict | None
    score: dict | None
    role_matches: list
    latest_skill_gap: dict | None
    latest_roadmap: dict | None
    latest_resume_review: dict | None
    recent_activity: list
