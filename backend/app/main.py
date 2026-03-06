from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routes.review import router as review_router
from app.routes.auth import router as auth_router


# -----------------------------
# Create FastAPI App
# -----------------------------
app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0"
)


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
async def root():
    return {"status": "running"}


# -----------------------------
# Include Routers
# -----------------------------
app.include_router(review_router)
app.include_router(auth_router)
