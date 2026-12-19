# Jobs Dashboard & ATS Tracker
Tracking code : WTC-C73XSVKZ

Cyber Tracking code: WTC-S597GLFW

**Live demo**: [Jobbdash](https://jobs-dashboard-web.onrender.com)

**YouTube Video:** [![Watch the video](https://youtube.com)](https://youtu.be/7bC8mowHgSw)


A full-stack career management dashboard, ATS keyword match calculator, and AI-assisted application tracker built with **Python FastAPI** and **React + Tailwind CSS**.
---

## 🏗️ Architecture
```text
Jobs_Dashboard/
├── backend/                  # Python FastAPI Backend
│   ├── main.py               # FastAPI entrypoint, middleware, routes
│   ├── database.py           # PostgreSQL/SQLite persistence & CRUD operations
│   ├── models.py             # Pydantic data schemas & validation models
│   ├── routers/              # Modular REST API route handlers
│   │   ├── jobs.py           # /api/jobs (CRUD, batch operations, stage moves)
│   │   ├── resumes.py        # /api/resumes (CRUD & document file upload/parse)
│   │   ├── profile.py        # /api/profile & /api/goals
│   │   ├── ats.py            # /api/ats/calculate
│   │   └── ai.py             # /api/ai/draft-email
│   └── services/             # Core backend business logic
│       ├── ats_service.py    # ATS scoring engine & keyword taxonomy
│       ├── ai_service.py     # Career Coach email draft generator
│       ├── file_service.py   # PDF / DOCX / TXT document text extraction
│       └── job_importer.py   # URL job listing scraper with SSRF protection
├── src/                      # React + TypeScript Frontend
│   ├── App.tsx               # Main state container with live backend sync
│   ├── components/           # UI components (Kanban, Table, ATS, Modals, etc.)
│   ├── services/api.ts       # Typed frontend client calling Python backend
│   ├── types.ts              # TypeScript domain models
│   └── utils/                # Client-side helpers (ATS calculator, file parser)
├── run_backend.py            # Runner script for Python server
├── requirements.txt          # Python dependencies
├── package.json              # Node.js dependencies & scripts
└── vite.config.ts            # Vite config with API proxy to localhost:8000
```

---

## 🚀 Quick Start

### 1. Install Dependencies

> Requires Python 3.10+ (Render uses 3.12) and Node.js 20+ (Render uses 22).

**Python Backend:**
```bash
pip install -r requirements.txt
```

**Frontend:**
```bash
npm install
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your GEMINI_API_KEY, DATABASE_URL, and other settings
```

#### Database Setup (PostgreSQL or SQLite)
The application operates in **hybrid database mode**:
- **PostgreSQL**: Set `DATABASE_URL` in `.env` (e.g. Neon, Supabase, AWS RDS, or local Docker).
  ```bash
  # Example for Neon / Supabase / Cloud Postgres:
  DATABASE_URL="postgresql://user:password@host:5432/dbname?sslmode=require"
  ```
- **SQLite Fallback**: If `DATABASE_URL` is omitted or empty, the backend automatically uses the local SQLite database (`backend/jobs_dashboard.db`).

#### Local PostgreSQL with Docker (Optional)
If you want to run PostgreSQL locally using Docker:
```bash
docker compose up -d
```
Then set in your `.env`:
```bash
DATABASE_URL="postgresql://postgres:postgres@localhost:5432/jobs_dashboard"
```

#### Migrate Existing SQLite Data to PostgreSQL
To migrate all your existing job applications, resumes, user profiles, and goals from SQLite to PostgreSQL:
```bash
# Preview what will be migrated without making changes:
python scripts/migrate_sqlite_to_postgres.py --dry-run

# Run the live migration:
python scripts/migrate_sqlite_to_postgres.py
```

To migrate your local SQLite data into a deployed Render Postgres instance, use its **External Database URL**:

```bash
python scripts/migrate_sqlite_to_postgres.py \
  --sqlite-path backend/jobs_dashboard.db \
  --postgres-url "postgresql://USER:PASSWORD@HOST/DATABASE?sslmode=require"
```

### 3. Run the System

**Terminal 1 — Python Backend:**
```bash
python run_backend.py
```
> 📍 Backend: `http://127.0.0.1:8000`
> 📖 API Docs: `http://127.0.0.1:8000/docs`

**Terminal 2 — Frontend:**
```bash
npm run dev
```
> 📍 Frontend: `http://localhost:5173`

---

## 🚢 Deploying to Render

This repo includes a [`render.yaml`](render.yaml) Blueprint that provisions everything in one sync:

1. A **Render Postgres** database (`jobs-dashboard-db`)
2. A **FastAPI web service** (`jobs-dashboard-api`)
3. A **static site** for the React frontend (`jobs-dashboard-web`)

The frontend automatically receives the backend URL through Render's `fromService` reference. The backend accepts `*.onrender.com` origins on Render, so the default static-site URL works without extra CORS configuration.

### One-click Blueprint deploy

1. Push this repository to GitHub/GitLab.
2. In the [Render Dashboard](https://dashboard.render.com), choose **New → Blueprint**.
3. Select the repository. Render detects `render.yaml`.
4. When prompted, provide:
   - `GEMINI_API_KEY` (optional — AI features fall back to templates/rules without it)
   - `OPENAI_API_KEY` (optional)
5. Click **Apply**. Render builds the backend and frontend, creates the database, and starts both services.

After the first deploy:

| Service | URL |
|---|---|
| Frontend | `https://jobs-dashboard-web.onrender.com` |
| API | `https://jobs-dashboard-api.onrender.com` |
| Health check | `https://jobs-dashboard-api.onrender.com/api/health` |
| API docs | `https://jobs-dashboard-api.onrender.com/docs` |

### Deploying manually (without the Blueprint)

Create the services in the Render Dashboard with these settings:

**Web service (backend)**
- Runtime: **Python**
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT --proxy-headers`
- Health check path: `/api/health`
- Environment variables:
  - `DATABASE_URL` — Render Postgres **Internal Database URL** (or a Neon/Supabase URL)
  - `CORS_ORIGINS` — your frontend URL, e.g. `https://your-frontend.onrender.com`
  - `PYTHON_VERSION` — `3.12.7`
  - `GEMINI_API_KEY` — optional

**Static site (frontend)**
- Build command: `npm ci --include=dev && npm run build`
- Publish directory: `dist`
- Environment variable:
  - `VITE_API_URL` — your backend URL, e.g. `https://your-api.onrender.com`
- Rewrite rule: `/*` → `/index.html`

### Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string. Required in production. | SQLite fallback (`backend/jobs_dashboard.db`) |
| `DATABASE_PATH` | SQLite file path (only when `DATABASE_URL` is unset) | `backend/jobs_dashboard.db` |
| `CORS_ORIGINS` | Comma-separated allowed frontend origins | `http://localhost:5173` |
| `CORS_ORIGIN_REGEX` | Optional regex for extra allowed origins (e.g. preview URLs) | empty |
| `VITE_API_URL` | Backend URL baked into the frontend build | empty (Vite dev proxy) |
| `GEMINI_API_KEY` | Gemini API key for AI-powered features | optional |
| `OPENAI_API_KEY` | Alternative AI provider | optional |
| `DB_POOL_MAX_SIZE` | PostgreSQL connection pool size | `15` (Blueprint sets `5`) |

### Render notes

- The **free** web service spins down after inactivity, so the first request after idle can take ~30–60 seconds.
- Render's free Postgres plan has limited storage/retention; upgrade the plan for production use.
- If you add a custom domain for the frontend, set `CORS_ORIGINS` on the backend to that exact origin (e.g. `https://jobs.example.com`).
- Run locally with PostgreSQL using `docker compose up -d`, then set `DATABASE_URL="postgresql://postgres:postgres@localhost:5432/jobs_dashboard"`.
- Build the frontend locally with:
  ```bash
  VITE_API_URL="http://localhost:8000" npm run build
  ```
- Run the backend locally in production mode with:
  ```bash
  uvicorn backend.main:app --host 0.0.0.0 --port 8000 --proxy-headers
  ```

---

## 🔌 API Endpoints

### Jobs (`/api/jobs`)
- `GET /api/jobs` — List jobs (`?stage=...`, `?priority=...`, `?search=...`)
- `POST /api/jobs` — Create or update a job application
- `GET /api/jobs/{id}` — Retrieve job details
- `PUT /api/jobs/{id}` — Update job details
- `DELETE /api/jobs/{id}` — Delete a job
- `POST /api/jobs/batch-delete` — Delete multiple jobs
- `POST /api/jobs/batch-stage` — Move multiple jobs to a new stage
- `PATCH /api/jobs/{id}/stage` — Move a single job's stage
- `PATCH /api/jobs/{id}/rating` — Update job priority rating (1–5)
- `POST /api/jobs/{id}/interviews/{interview_id}/complete` — Mark interview completed

### Resumes (`/api/resumes`)
- `GET /api/resumes` — List all resume versions
- `POST /api/resumes` — Create/update resume version
- `GET /api/resumes/{id}` — Retrieve single resume
- `DELETE /api/resumes/{id}` — Delete resume version
- `POST /api/resumes/upload` — Upload PDF/DOCX/TXT and extract text/skills

### Profile & Goals (`/api`)
- `GET /api/profile` — Get user profile
- `PUT /api/profile` — Update user profile
- `GET /api/goals` — Get user goals
- `PUT /api/goals` — Save user goals
- `POST /api/reset-demo` — Reset database to sample dataset

### ATS Match Engine (`/api/ats`)
- `POST /api/ats/calculate` — Calculate ATS score with keyword taxonomy matching

### Career Coach AI (`/api/ai`)
- `POST /api/ai/draft-email` — Generate personalized email drafts (Thank You, Follow-up, Negotiation, Withdrawal)
