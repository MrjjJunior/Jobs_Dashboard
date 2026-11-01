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

# Enable CORS for local React/Vite development
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

cors_origins = [
    origin.strip().rstrip("/")
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173"
    ).split(",")
    if origin.strip()
]

print(f"CORS allowed origins: {cors_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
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
