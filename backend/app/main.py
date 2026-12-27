"""
QUANTARA — Quantitative AI Evaluation Backend Entrypoint.

Starts FastAPI, initializes SQLite tables, optionally seeds transparent
real-engine sample runs, and registers all modular API routers.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import adaptive, agents, analysis, arena, overview, reports, simulations
from app.config import settings
from app.database.connection import Base, SessionLocal, engine
from app.database.seed import seed_initial_data


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_initial_data(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="QUANTARA — Quantitative AI Evaluation API",
    description="Measure Intelligence. Test Resilience. Evaluate Recovery.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(overview.router)
app.include_router(simulations.router)
app.include_router(agents.router)
app.include_router(analysis.router)
app.include_router(arena.router)
app.include_router(adaptive.router)
app.include_router(reports.router)


@app.get("/api/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "service": "QUANTARA",
        "tagline": "Measure Intelligence. Test Resilience. Evaluate Recovery.",
        "execution_mode": settings.active_execution_mode,
    }
