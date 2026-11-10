import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Allow running this file directly (e.g. `python3 main.py` from the backend
# directory): re-import the app through the `backend` package so the relative
# imports below resolve correctly.
if __name__ == "__main__" and __package__ in (None, ""):
    sys.path.insert(0, str(PROJECT_ROOT))
    import uvicorn

    from backend.main import app

    uvicorn.run(app, host="127.0.0.1", port=8000)
    raise SystemExit(0)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables (always from the project root .env)
load_dotenv(PROJECT_ROOT / ".env")

from .database import init_db, close_db, get_db_info
from .routers import jobs, resumes, profile, ats, ai

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database on startup (PostgreSQL if DATABASE_URL is set, else SQLite)
    init_db()
    yield
    # Cleanup database connection pool on shutdown
    close_db()

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="Jobs Dashboard API",
    description="Python FastAPI backend for Job Application & Career Dashboard",
    version="1.0.0",
    lifespan=lifespan
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Enable CORS for the React frontend (local dev and deployed static site)
cors_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173"
    ).split(",")
    if origin.strip()
]

# Optional regex for additional allowed origins (e.g. Render preview URLs).
cors_origin_regex = os.getenv("CORS_ORIGIN_REGEX", "").strip() or None

# On Render, always accept onrender.com origins as a safe fallback so the
# static site and preview environments work even before env vars resolve.
if not cors_origin_regex and os.getenv("RENDER"):
    cors_origin_regex = r"^https://[a-z0-9-]+\.onrender\.com$"

print(f"CORS allowed origins: {cors_origins}")
if cors_origin_regex:
    print(f"CORS allowed origin regex: {cors_origin_regex}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_origin_regex=cors_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include Routers
app.include_router(jobs.router)
app.include_router(resumes.router)
app.include_router(profile.router)
app.include_router(ats.router)
app.include_router(ai.router)

@app.get("/api/health")
def health_check():
    return {
        "status": "online",
        "service": "Jobs Dashboard Python Backend",
        "version": "1.0.0",
        "database": get_db_info()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
