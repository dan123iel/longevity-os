"""
Longevity OS — API entry point
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.db.models import Base
from src.db.session import engine
from src.modules.auth.router import router as auth_router
from src.modules.biomarker.router import router as biomarker_router
from src.modules.tracking.router import router as tracking_router
from src.utils.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(
    title="Longevity OS",
    description="A personal health API built on Medicine 3.0 principles.",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if settings.debug else [],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(biomarker_router, prefix="/api/v1")
app.include_router(tracking_router, prefix="/api/v1")


@app.get("/", tags=["Health"], include_in_schema=False)
async def root():
    return {"name": "Longevity OS", "version": "0.1.0", "status": "running"}


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy"}
