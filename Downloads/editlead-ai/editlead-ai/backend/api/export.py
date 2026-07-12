from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from database.db import get_db
from database.lead_repository import LeadRepository
from exports.export_service import export_to_csv, export_to_excel, export_to_google_sheets_csv

router = APIRouter(prefix="/api/export", tags=["export"])


@router.get("/csv")
def export_csv(db: Session = Depends(get_db)):
    leads = LeadRepository(db).get_all_for_export()
    buffer = export_to_csv(leads)
    return StreamingResponse(
        buffer,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=editlead_leads.csv"},
    )


@router.get("/excel")
def export_excel(db: Session = Depends(get_db)):
    leads = LeadRepository(db).get_all_for_export()
    buffer = export_to_excel(leads)
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=editlead_leads.xlsx"},
    )


@router.get("/google-sheets-csv")
def export_google_sheets_csv(db: Session = Depends(get_db)):
    leads = LeadRepository(db).get_all_for_export()
    buffer = export_to_google_sheets_csv(leads)
    return StreamingResponse(
        buffer,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=editlead_leads_google_sheets.csv"},
    )
