from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import logging
import os

from backend.core.database import engine, Base
from backend.routers import chat, plan, dashboard

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting AI Fitness Platform...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables ready")
    yield
    logger.info("Shutting down...")

app = FastAPI(title="AI Fitness Orchestrator", version="1.0.0", lifespan=lifespan)

app.add_middleware(CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://streamlit:8501", "*"],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

os.makedirs("videos", exist_ok=True)
app.mount("/videos", StaticFiles(directory="videos"), name="videos")

app.include_router(chat.router, prefix="/api/v1", tags=["chat"])
app.include_router(plan.router, prefix="/api/v1", tags=["plans"])
app.include_router(dashboard.router, prefix="/api/v1", tags=["analytics"])

@app.get("/health")
async def health():
    return {"status": "healthy", "version": "1.0.0"}
