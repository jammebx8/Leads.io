# EditLead AI

Automated lead generation for freelance video editors and editing agencies.
EditLead AI searches YouTube for creators matching your criteria, analyzes their
channel activity, scores them as outreach opportunities, and surfaces publicly
available contact information — all in one dashboard.

> **What this is not:** a YouTube downloader, an email scraper that bypasses
> logins/CAPTCHAs, or a private-data tool. Every data point comes from the
> official YouTube Data API v3 or from publicly visible page text (the same
> info any visitor to the channel could read).

---

## 1. How it works

1. You set search criteria (niche, subscriber range, minimum views, upload
   frequency, country, language, lead count).
2. The backend queries the YouTube Data API for matching channels.
3. For each channel it pulls the latest videos and computes engagement /
   upload-consistency metrics.
4. It parses the channel's public "About" description for an email address
   and social links (Instagram, Twitter/X, LinkedIn, website, Discord, TikTok).
5. It classifies the channel's niche and computes a 0–100 Opportunity Score.
6. Everything is stored and shown live in the dashboard, with CSV/Excel export.

---

## 2. Tech stack

**Backend:** Python 3.12, FastAPI, YouTube Data API v3, BeautifulSoup, Pandas,
OpenPyXL, SQLAlchemy (SQLite in dev, PostgreSQL in prod).

**Frontend:** Next.js 15, React, TypeScript, TailwindCSS, Lucide Icons.

**Deployment:** Docker Compose (backend + frontend + Postgres), or Vercel for
the frontend.

---

## 3. Folder structure

```
editlead-ai/
├── backend/
│   ├── api/              # FastAPI routers (leads, search, export)
│   ├── services/         # YouTube client, analyzer, scorer, contact extractor
│   ├── utils/             # config + logging
│   ├── database/          # SQLAlchemy engine/session + repository pattern
│   ├── models/             # ORM models + Pydantic schemas
│   ├── exports/            # CSV / Excel export builders
│   ├── main.py              # FastAPI app entrypoint
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── frontend/
│   ├── app/                 # Next.js App Router pages + layout
│   ├── components/          # Navbar, Sidebar, Table, Drawer, Cards, etc.
│   ├── lib/                  # API client + utils
│   ├── types/                  # Shared TypeScript types
│   ├── package.json
│   ├── .env.example
│   └── Dockerfile
└── docker-compose.yml
```

---

## 4. Prerequisites

- Python 3.12+
- Node.js 20+
- A **YouTube Data API v3** key (free tier available):
  1. Go to https://console.cloud.google.com/
  2. Create a project (or use an existing one).
  3. Enable **"YouTube Data API v3"** under APIs & Services.
  4. Create credentials → API key.
  5. (Recommended) Restrict the key to the YouTube Data API v3.

The API has a daily quota (10,000 units/day on the free tier). A `search.list`
call costs 100 units, so keep `max_leads` reasonable while testing.

---

## 5. Local development (without Docker)

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env and paste your YOUTUBE_API_KEY

uvicorn main:app --reload --port 8000
```

The API is now live at `http://localhost:8000` (interactive docs at `/docs`).

### Frontend

```bash
cd frontend
npm install

cp .env.example .env.local
# NEXT_PUBLIC_API_URL=http://localhost:8000

npm run dev
```

The dashboard is now live at `http://localhost:3000`.

---

## 6. Running with Docker

```bash
cp backend/.env.example backend/.env
# Edit backend/.env and set YOUTUBE_API_KEY

docker compose up --build
```

This starts:
- `backend` on `http://localhost:8000`
- `frontend` on `http://localhost:3000`
- `db` (Postgres) on `localhost:5432`

---

## 7. Deploying

- **Frontend:** Deploy the `frontend/` folder to Vercel. Set the
  `NEXT_PUBLIC_API_URL` environment variable to your backend's public URL.
- **Backend:** Deploy the `backend/` folder (with its Dockerfile) to any
  container host (Render, Railway, Fly.io, ECS, etc.). Set `DATABASE_URL` to
  a managed Postgres instance and `YOUTUBE_API_KEY` in the environment.

---

## 8. REST API reference

| Method | Endpoint                        | Description                              |
|--------|----------------------------------|-------------------------------------------|
| GET    | `/api/leads`                    | List leads (filter/sort/paginate)         |
| GET    | `/api/leads/{id}`                | Get a single lead                         |
| DELETE | `/api/leads/{id}`                | Delete a lead                             |
| POST   | `/api/leads/{id}/bookmark`       | Toggle bookmark on a lead                 |
| POST   | `/api/search`                    | Run a search (streams progress events)    |
| GET    | `/api/export/csv`                | Export all leads as CSV                   |
| GET    | `/api/export/excel`              | Export all leads as Excel (.xlsx)         |
| GET    | `/api/export/google-sheets-csv`  | Export as Google Sheets-compatible CSV    |

`POST /api/search` streams `text/event-stream` progress events shaped like:

```json
{ "stage": "analyzing", "message": "Analyzing videos for MyChannel...", "percent": 42, "leads_found": 6 }
```

Stages: `searching → collecting → analyzing → scoring → completed` (or `error`).

---

## 9. Opportunity Score

A 0–100 score blending:

- Upload consistency (25%)
- Subscriber count vs. the "sweet spot" for outreach (20%) — channels large
  enough to afford an editor but not yet running an in-house team
- View-to-subscriber engagement (20%)
- Recency of last upload (15%)
- Upload frequency (10%)
- Availability of public contact info (10%)

The classifier and scorer both live in `backend/services/` as small, readable
modules — swap in an LLM-based niche classifier later without touching the
rest of the pipeline.

---

## 10. Notes on compliance

- All channel/video data comes from the official YouTube Data API v3.
- Contact info is extracted only from text already public on the channel
  page (the description) and, optionally, from a plain-GET fetch of a linked
  public website's homepage — no login walls, no CAPTCHA bypass, no scraping
  of private data.
- If an email or social link isn't publicly visible, the field is simply left
  blank rather than guessed.
