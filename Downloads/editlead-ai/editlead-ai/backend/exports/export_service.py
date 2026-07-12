import io
import json

import pandas as pd

from models.lead import Lead

EXPORT_COLUMNS = [
    "channel_name", "channel_url", "channel_id", "niche", "score",
    "subscriber_count", "average_views", "upload_frequency_per_week",
    "consistency_score", "last_upload", "video_count", "country",
    "business_email", "instagram", "twitter", "linkedin", "website",
    "discord", "tiktok", "created_at",
]


def _leads_to_dataframe(leads: list[Lead]) -> pd.DataFrame:
    rows = []
    for lead in leads:
        row = {col: getattr(lead, col, None) for col in EXPORT_COLUMNS}
        rows.append(row)
    return pd.DataFrame(rows, columns=EXPORT_COLUMNS)


def export_to_csv(leads: list[Lead]) -> io.BytesIO:
    df = _leads_to_dataframe(leads)
    buffer = io.BytesIO()
    df.to_csv(buffer, index=False, encoding="utf-8")
    buffer.seek(0)
    return buffer


def export_to_google_sheets_csv(leads: list[Lead]) -> io.BytesIO:
    # Google Sheets-compatible CSV: UTF-8 with BOM avoids encoding issues on import
    df = _leads_to_dataframe(leads)
    buffer = io.BytesIO()
    df.to_csv(buffer, index=False, encoding="utf-8-sig")
    buffer.seek(0)
    return buffer


def export_to_excel(leads: list[Lead]) -> io.BytesIO:
    df = _leads_to_dataframe(leads)
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Leads")
        worksheet = writer.sheets["Leads"]
        for i, col in enumerate(df.columns, start=1):
            max_len = max(df[col].astype(str).map(len).max() if not df.empty else 0, len(col)) + 2
            worksheet.column_dimensions[worksheet.cell(row=1, column=i).column_letter].width = min(max_len, 50)
    buffer.seek(0)
    return buffer
