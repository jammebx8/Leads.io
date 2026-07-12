import json
from typing import Optional

from sqlalchemy.orm import Session
from sqlalchemy import desc

from models.lead import Lead


class LeadRepository:
    def __init__(self, db: Session):
        self.db = db

    def upsert(self, lead_data: dict) -> Lead:
        """Insert a new lead, or update an existing one matched by channel_id."""
        existing = (
            self.db.query(Lead)
            .filter(Lead.channel_id == lead_data["channel_id"])
            .first()
        )

        if "score_reasons" in lead_data and isinstance(lead_data["score_reasons"], list):
            lead_data = {**lead_data, "score_reasons": json.dumps(lead_data["score_reasons"])}

        if existing:
            for key, value in lead_data.items():
                setattr(existing, key, value)
            self.db.commit()
            self.db.refresh(existing)
            return existing

        lead = Lead(**lead_data)
        self.db.add(lead)
        self.db.commit()
        self.db.refresh(lead)
        return lead

    def get_all(
        self,
        niche: Optional[str] = None,
        min_score: Optional[float] = None,
        search: Optional[str] = None,
        sort_by: str = "score",
        sort_desc: bool = True,
        page: int = 1,
        page_size: int = 25,
    ) -> tuple[list[Lead], int]:
        query = self.db.query(Lead)

        if niche:
            query = query.filter(Lead.niche == niche)
        if min_score is not None:
            query = query.filter(Lead.score >= min_score)
        if search:
            like = f"%{search}%"
            query = query.filter(Lead.channel_name.ilike(like))

        total = query.count()

        sort_column = getattr(Lead, sort_by, Lead.score)
        query = query.order_by(desc(sort_column) if sort_desc else sort_column)

        query = query.offset((page - 1) * page_size).limit(page_size)
        return query.all(), total

    def get_by_id(self, lead_id: str) -> Optional[Lead]:
        return self.db.query(Lead).filter(Lead.id == lead_id).first()

    def delete(self, lead_id: str) -> bool:
        lead = self.get_by_id(lead_id)
        if not lead:
            return False
        self.db.delete(lead)
        self.db.commit()
        return True

    def toggle_bookmark(self, lead_id: str) -> Optional[Lead]:
        lead = self.get_by_id(lead_id)
        if not lead:
            return None
        lead.bookmarked = 0 if lead.bookmarked else 1
        self.db.commit()
        self.db.refresh(lead)
        return lead

    def get_all_for_export(self) -> list[Lead]:
        return self.db.query(Lead).order_by(desc(Lead.score)).all()
