import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from database.db import get_db
from models.schemas import SearchRequest
from services.lead_search_service import run_lead_search

router = APIRouter(prefix="/api/search", tags=["search"])


@router.post("")
def search_leads(req: SearchRequest, db: Session = Depends(get_db)):
    """
    Streams newline-delimited JSON progress events as the search runs
    (Server-Sent-Events style), so the frontend can show a live progress
    bar + log feed + table updates, per the "Search Progress" spec.
    """
    def event_stream():
        for event in run_lead_search(db, req):
            yield f"data: {json.dumps(event)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
