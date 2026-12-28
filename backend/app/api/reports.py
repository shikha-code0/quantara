"""Evaluation Reports API endpoints (MongoDB Atlas edition)."""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from pymongo import DESCENDING
from pymongo.database import Database

from app.database.connection import get_db
from app.database.models import ensure_iso
from app.services.report_service import generate_report

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("")
def list_reports(db: Database = Depends(get_db)):
    rows = list(db.evaluation_reports.find({}).sort("created_at", DESCENDING))
    return [
        {
            "id": r["id"],
            "run_id": r["run_id"],
            "comparison_id": r.get("comparison_id"),
            "title": r["title"],
            "summary": (r.get("report_data") or {}).get("summary", {}),
            "is_sample": (r.get("report_data") or {}).get("is_sample", False),
            "created_at": ensure_iso(r.get("created_at")),
        }
        for r in rows
    ]


@router.post("/generate/{run_id}", status_code=201)
def create_report(run_id: str, comparison_id: str | None = None, db: Database = Depends(get_db)):
    try:
        return generate_report(db, run_id=run_id, comparison_id=comparison_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/{report_id}")
def get_report(report_id: str, db: Database = Depends(get_db)):
    report = db.evaluation_reports.find_one({"_id": report_id})
    if not report:
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found.")
    return {
        "id": report["id"],
        "run_id": report["run_id"],
        "comparison_id": report.get("comparison_id"),
        "title": report["title"],
        "report_data": report.get("report_data", {}),
        "markdown_content": report["markdown_content"],
        "created_at": ensure_iso(report.get("created_at")),
    }


@router.get("/{report_id}/export")
def export_report_markdown(report_id: str, db: Database = Depends(get_db)):
    report = db.evaluation_reports.find_one({"_id": report_id})
    if not report:
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found.")
    filename = f"quantara-report-{report['id'][:8]}.md"
    return PlainTextResponse(
        content=report["markdown_content"],
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
