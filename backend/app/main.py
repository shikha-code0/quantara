"""
QUANTARA — Quantitative AI Evaluation Backend Entrypoint.

Starts FastAPI, verifies MongoDB Atlas connectivity and indexes,
optionally seeds transparent real-engine sample runs if empty,
and registers all modular API routers.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import adaptive, agents, analysis, arena, overview, reports, simulations
from app.config import settings
from app.database.connection import close_mongo, get_client, init_mongo
from app.database.seed import seed_initial_data


@asynccontextmanager
async def lifespan(_app: FastAPI):
    db = init_mongo()
    seed_initial_data(db)
    yield
    close_mongo()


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


@app.get("/", tags=["Health"])
def root_info():
    return {
        "service": "QUANTARA",
        "full_name": "QUANTARA — Quantitative AI Evaluation",
        "tagline": "Measure Intelligence. Test Resilience. Evaluate Recovery.",
        "environment": settings.APP_ENV,
        "docs": "/docs",
        "health": "/api/health",
    }


@app.get("/api/health", tags=["Health"])
@app.get("/healthz", tags=["Health"])
def health_check():
    db_ok = False
    try:
        get_client().admin.command("ping")
        db_ok = True
    except Exception:
        db_ok = False

    payload = {
        "status": "ok" if db_ok else "degraded",
        "service": "QUANTARA",
        "tagline": "Measure Intelligence. Test Resilience. Evaluate Recovery.",
        "environment": settings.APP_ENV,
        "execution_mode": settings.active_execution_mode,
        "database": "mongodb_atlas",
        "database_connected": db_ok,
    }
    return JSONResponse(status_code=200 if db_ok else 503, content=payload)
