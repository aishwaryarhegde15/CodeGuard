from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from pydantic import BaseModel

from app.core.config import settings
from app.routes.review import router as review_router
from app.routes.auth import router as auth_router
from app.routes.upload import router as upload_router
from app.routes.history import router as history_router
from app.routes.github import router as github_router
from app.routes.export import router as export_router
from app.core.rate_limit import limiter

# -----------------------------
# Create FastAPI App
# -----------------------------
app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0"
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# -----------------------------
# CORS Configuration
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Health Check
# -----------------------------
@app.get("/")
@limiter.limit("10/minute")
async def root(request: Request):
    return {"status": "running"}

# -----------------------------
# Include Routers
# -----------------------------
app.include_router(review_router)
app.include_router(auth_router)
app.include_router(upload_router)
app.include_router(history_router)
app.include_router(github_router)
app.include_router(export_router)
