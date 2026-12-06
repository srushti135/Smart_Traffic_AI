from fastapi import APIRouter, UploadFile, File, HTTPException
from sqlalchemy import func

from database.db_manager import session_scope
from database.models import Analysis, Incident

router = APIRouter(prefix="/api")


@router.get("/health")
def health():
    return {"status": "online", "service": "Smart Traffic Intelligence"}


@router.get("/analyses")
def list_analyses(limit: int = 100):
    with session_scope() as session:
        rows = session.query(Analysis).order_by(Analysis.created_at.desc()).limit(limit).all()
        return [
            {
                "id": row.id,
                "filename": row.filename,
                "created_at": row.created_at.isoformat(),
                "total_vehicles": row.total_vehicles,
                "density": row.density,
                "peak_vehicles": row.peak_vehicles,
            }
            for row in rows
        ]


@router.get("/analytics")
def analytics():
    with session_scope() as session:
        row_count = session.query(func.count(Analysis.id)).scalar() or 0
        total = session.query(func.coalesce(func.sum(Analysis.total_vehicles), 0)).scalar() or 0
        incidents = session.query(func.count(Incident.id)).scalar() or 0
        heavy = session.query(func.count(Analysis.id)).filter(Analysis.density == "Heavy").scalar() or 0
        return {"processed_videos": row_count, "total_vehicles": total, "potential_incidents": incidents, "heavy_events": heavy}
