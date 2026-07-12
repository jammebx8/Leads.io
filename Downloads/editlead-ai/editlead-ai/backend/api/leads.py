import json

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database.db import get_db
from database.lead_repository import LeadRepository
from models.schemas import LeadOut

router = APIRouter(prefix="/api/leads", tags=["leads"])


def _to_out(lead) -> dict:
    data = {c.name: getattr(lead, c.name) for c in lead.__table__.columns}
    if data.get("score_reasons"):
        try:
            data["score_reasons"] = json.loads(data["score_reasons"])
        except (TypeError, json.JSONDecodeError):
            data["score_reasons"] = []
    else:
        data["score_reasons"] = []
    data["bookmarked"] = bool(data.get("bookmarked"))
    return data


@router.get("")
def list_leads(
    niche: str | None = None,
    min_score: float | None = None,
    search: str | None = None,
    sort_by: str = "score",
    sort_desc: bool = True,
    page: int = Query(1, ge=1),
    page_size: int = Query(25, ge=1, le=100),
    db: Session = Depends(get_db),
):
    repo = LeadRepository(db)
    leads, total = repo.get_all(
        niche=niche, min_score=min_score, search=search,
        sort_by=sort_by, sort_desc=sort_desc, page=page, page_size=page_size,
    )
    return {
        "items": [LeadOut(**_to_out(lead)) for lead in leads],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/{lead_id}", response_model=LeadOut)
def get_lead(lead_id: str, db: Session = Depends(get_db)):
    repo = LeadRepository(db)
    lead = repo.get_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return LeadOut(**_to_out(lead))


@router.delete("/{lead_id}")
def delete_lead(lead_id: str, db: Session = Depends(get_db)):
    repo = LeadRepository(db)
    deleted = repo.delete(lead_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Lead not found")
    return {"success": True}


@router.post("/{lead_id}/bookmark", response_model=LeadOut)
def toggle_bookmark(lead_id: str, db: Session = Depends(get_db)):
    repo = LeadRepository(db)
    lead = repo.toggle_bookmark(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return LeadOut(**_to_out(lead))
