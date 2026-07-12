from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database.db import init_db
from utils.config import settings
from utils.logger import get_logger

from api import leads, search, export

logger = get_logger(__name__)

app = FastAPI(
    title="EditLead AI",
    description="Lead generation for freelance video editors - discover YouTube creators who need an editor.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(leads.router)
app.include_router(search.router)
app.include_router(export.router)


@app.on_event("startup")
def on_startup():
    logger.info(f"Starting EditLead AI backend (env={settings.env})")
    init_db()


@app.get("/")
def root():
    return {"name": "EditLead AI API", "status": "ok", "version": "1.0.0"}


@app.get("/health")
def health():
    return {"status": "healthy"}
