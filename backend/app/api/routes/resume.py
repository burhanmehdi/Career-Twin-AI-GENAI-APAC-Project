from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.db.session import get_db
from app.models import Resume, User
from app.services.repositories import log_activity
from app.services.resume_parser import extract_text, structure_resume

router = APIRouter(prefix="/resume", tags=["resume"])


@router.post("/upload")
async def upload_resume(file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(current_user)):
    if not file.filename or not file.filename.lower().endswith((".pdf", ".docx")):
        raise HTTPException(status_code=400, detail="Upload a PDF or DOCX resume.")
    content = await file.read()
    try:
        text = extract_text(file.filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not text:
        raise HTTPException(status_code=422, detail="No readable text was found in the resume.")
    extracted = structure_resume(text)
    resume = Resume(user_id=user.id, filename=file.filename, content_text=text, extracted=extracted)
    db.add(resume)
    log_activity(db, user.id, "resume_uploaded", {"filename": file.filename})
    db.commit()
    db.refresh(resume)
    return {"id": resume.id, "filename": resume.filename, "extracted": extracted}
