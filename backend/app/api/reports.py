"""Evaluation Reports API endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import EvaluationReport
from app.services.report_service import generate_report

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("")
def list_reports(db: Session = Depends(get_db)):
    rows = db.query(EvaluationReport).order_by(EvaluationReport.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "run_id": r.run_id,
            "comparison_id": r.comparison_id,
            "title": r.title,
            "summary": (r.report_data or {}).get("summary", {}),
            "is_sample": (r.report_data or {}).get("is_sample", False),
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]


@router.post("/generate/{run_id}", status_code=201)
def create_report(run_id: str, comparison_id: str | None = None, db: Session = Depends(get_db)):
    try:
        report = generate_report(db, run_id=run_id, comparison_id=comparison_id)
        return {
            "id": report.id,
            "run_id": report.run_id,
            "comparison_id": report.comparison_id,
            "title": report.title,
            "report_data": report.report_data,
            "markdown_content": report.markdown_content,
            "created_at": report.created_at.isoformat(),
        }
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/{report_id}")
def get_report(report_id: str, db: Session = Depends(get_db)):
    report = db.query(EvaluationReport).filter(EvaluationReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found.")
    return {
        "id": report.id,
        "run_id": report.run_id,
        "comparison_id": report.comparison_id,
        "title": report.title,
        "report_data": report.report_data,
        "markdown_content": report.markdown_content,
        "created_at": report.created_at.isoformat(),
    }


@router.get("/{report_id}/export")
def export_report_markdown(report_id: str, db: Session = Depends(get_db)):
    report = db.query(EvaluationReport).filter(EvaluationReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail=f"Report '{report_id}' not found.")
    filename = f"quantara-report-{report.id[:8]}.md"
    return PlainTextResponse(
        content=report.markdown_content,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
