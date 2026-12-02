import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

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

# Configure CORS
# 1. Parse origins from environment variables (stripping whitespace, quotes, trailing slashes)
env_cors_raw = os.getenv("CORS_ORIGINS") or os.getenv("CORS_ORIGIN") or os.getenv("FRONTEND_URL") or ""
env_origins = [
    origin.strip().strip('"\'').rstrip("/")
    for origin in env_cors_raw.split(",")
    if origin.strip().strip('"\'')
]

# 2. Default allowed origins for local development and known Render frontend
default_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://localhost:4173",
    "https://jobs-dashboard-o27p.onrender.com",
]

# 3. Combine unique origins preserving order
cors_origins = list(dict.fromkeys(default_origins + env_origins))

print(f"CORS allowed origins: {cors_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_origin_regex=r"^https://.*\.onrender\.com$",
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
        "allowed_origins": cors_origins,
        "database": get_db_info()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=True)
