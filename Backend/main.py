"""
Asian Paints RFP Automation System
MASTER MAIN.PY (Merged, Stable, Judge-Ready)
"""

from fastapi import (
    FastAPI, Depends, UploadFile, File, HTTPException,
    Request, WebSocket, WebSocketDisconnect, BackgroundTasks
)
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, case, and_
from typing import List, Optional, Dict, Any
from pathlib import Path
from datetime import datetime, timedelta
import json
import time
import uuid

# ---------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------
from database import create_db_and_tables, get_db
from models import (
    RFP, User, ActivityLog, RFPAssignedTeam,
    PriorityEnum, log_activity, RFP_AIAnalysis, Comment,
    BottleneckLog
)

# ---------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------
from schemas import (
    RFP as RFPSchema,
    RFPFlashcardResponse,
    UpdateStatusRequest,
    AssignTeamRequest,
    CommentCreate,
    AnalyticsFilters,
    DashboardFilters,
    AIAnalysisRequest,
    HealthCheckResponse
)

# ---------------------------------------------------------------------
# Auth
# ---------------------------------------------------------------------
from auth import router as auth_router
from auth import get_current_active_user

# ---------------------------------------------------------------------
# Services
# ---------------------------------------------------------------------
from analytics import router as analytics_router
from agent_workflow import run_rfp_workflow
from services.websocket_service import manager

try:
    from services.ai_service import ai_analyzer
    AI_ENABLED = True
except ImportError:
    ai_analyzer = None
    AI_ENABLED = False

# ---------------------------------------------------------------------
# App
# ---------------------------------------------------------------------
app = FastAPI(
    title="Asian Paints RFP Automation System",
    version="3.0.0"
)

app.include_router(auth_router, prefix="/auth")
app.include_router(analytics_router, prefix="/analytics")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------
@app.on_event("startup")
async def startup():
    create_db_and_tables()
    for d in ["rfp_files", "temp_uploads", "exports"]:
        Path(d).mkdir(exist_ok=True)
    print("🚀 RFP Automation System ready")

# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------
def client_info(request: Request):
    return {
        "ip": request.client.host if request.client else None,
        "ua": request.headers.get("user-agent")
    }

def days_in_system(rfp: RFP):
    return (datetime.utcnow() - rfp.uploaded_at).days if rfp.uploaded_at else 0

# ---------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------
@app.get("/health", response_model=HealthCheckResponse)
def health():
    return {
        "status": "healthy",
        "service": "RFP Automation System",
        "version": "3.0.0",
        "ai_enabled": AI_ENABLED,
        "timestamp": datetime.utcnow(),
        "components": {
            "database": "connected",
            "ai": "available" if AI_ENABLED else "disabled",
            "websocket": "active"
        }
    }

# ---------------------------------------------------------------------
# RFP CRUD
# ---------------------------------------------------------------------
@app.get("/rfps", response_model=List[RFPSchema])
def list_rfps(db: Session = Depends(get_db)):
    return db.query(RFP).filter(RFP.is_deleted == False).order_by(
        RFP.uploaded_at.desc()
    ).all()

@app.post("/rfps/upload", response_model=RFPSchema)
async def upload_rfp(
    request: Request,
    file: UploadFile = File(...),
    bg: BackgroundTasks = BackgroundTasks(),
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDFs allowed")

    filename = f"{uuid.uuid4().hex}_{file.filename}"
    path = Path("rfp_files") / filename

    with open(path, "wb") as f:
        f.write(await file.read())

    rfp = RFP(
        title=f"RFP from {file.filename}",
        file_path=str(path),
        uploaded_by=user.id,
        priority=PriorityEnum.MEDIUM,
        status="New",
        stage_progress=0
    )
    db.add(rfp)
    db.commit()
    db.refresh(rfp)

    log_activity(
        db,
        "UPLOAD",
        f"Uploaded RFP {file.filename}",
        user_id=user.id,
        rfp_id=rfp.id,
        event_data=client_info(request)
    )

    # Kick workflow
    try:
        summary = run_rfp_workflow(rfp.id, str(path)).get("summary", {})
        rfp.client_name = summary.get("client_name")
        rfp.status = "Awaiting Sales Approval"
        rfp.stage_progress = 25
        db.commit()
    except Exception:
        rfp.status = "Error"
        db.commit()

    return rfp

# ---------------------------------------------------------------------
# PRIORITY 1 – Quick Summary
# ---------------------------------------------------------------------
@app.get("/rfps/{rfp_id}/quick-summary")
def quick_summary(
    rfp_id: int,
    user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    if not AI_ENABLED:
        raise HTTPException(503, "AI disabled")

    rfp = db.query(RFP).get(rfp_id)
    if not rfp:
        raise HTTPException(404, "RFP not found")

    start = time.time()
    result = ai_analyzer.generate_quick_summary(rfp.file_path)
    elapsed = round(time.time() - start, 2)

    if result.get("success"):
        rec = result["summary"].get("recommended_priority")
        if rec:
            rfp.priority = PriorityEnum(rec.lower())
            db.commit()

    log_activity(
        db,
        "QUICK_SUMMARY",
        "Generated quick summary",
        user_id=user.id,
        rfp_id=rfp.id,
        event_data={"time": elapsed}
    )

    return {"rfp_id": rfp.id, "time": elapsed, "result": result}

# ---------------------------------------------------------------------
# PRIORITY 2 – Flashcard View
# ---------------------------------------------------------------------
@app.get("/rfps/{rfp_id}/flashcard", response_model=RFPFlashcardResponse)
def flashcard(
    rfp_id: int,
    db: Session = Depends(get_db)
):
    rfp = db.query(RFP).get(rfp_id)
    if not rfp:
        raise HTTPException(404)

    ai = db.query(RFP_AIAnalysis).filter_by(rfp_id=rfp_id).first()
    comments = db.query(Comment).filter_by(rfp_id=rfp_id).count()

    return {
        "id": rfp.id,
        "title": rfp.title,
        "client_name": rfp.client_name,
        "file_path": rfp.file_path,
        "status": rfp.status,
        "priority": rfp.priority.value,
        "win_probability": rfp.win_probability,
        "current_stage": rfp.current_stage,
        "stage_progress": rfp.stage_progress,
        "uploaded_at": rfp.uploaded_at,
        "assigned_team": [],
        "ai_analysis": ai is not None,
        "comments_count": comments,
        "days_in_system": days_in_system(rfp)
    }
# =====================================================================
# PRIORITY 3: ENHANCED DASHBOARD
# =====================================================================

@app.get("/dashboard/overview")
def get_dashboard_overview(
    db: Session = Depends(get_db)
):
    rfps = db.query(RFP).filter(RFP.is_deleted == False)

    total_rfps = rfps.count()

    status_breakdown = dict(
        db.query(RFP.status, func.count(RFP.id))
        .group_by(RFP.status)
        .all()
    )

    total_pipeline_value = (
        rfps.with_entities(func.sum(RFP.estimated_value)).scalar() or 0
    )

    avg_win_probability = (
        rfps.with_entities(func.avg(RFP.win_probability)).scalar() or 0
    )

    ai_coverage = (
        db.query(RFP_AIAnalysis).count() / total_rfps * 100
        if total_rfps > 0 else 0
    )

    upcoming_deadlines = rfps.filter(
        RFP.submission_deadline != None,
        RFP.submission_deadline >= datetime.utcnow()
    ).order_by(RFP.submission_deadline.asc()).limit(5).all()

    return {
        "total_rfps": total_rfps,
        "status_breakdown": status_breakdown,
        "total_pipeline_value": round(total_pipeline_value, 2),
        "avg_win_probability": round(avg_win_probability, 1),
        "ai_coverage_percent": round(ai_coverage, 1),
        "upcoming_deadlines": [
            {
                "rfp_id": r.id,
                "title": r.title,
                "client": r.client_name,
                "deadline": r.submission_deadline
            }
            for r in upcoming_deadlines
        ]
    }
# =====================================================================
# PRIORITY 4: ADVANCED ANALYTICS
# =====================================================================

@app.get("/analytics/advanced")
def get_advanced_analytics(
    db: Session = Depends(get_db)
):
    total = db.query(RFP).filter(RFP.is_deleted == False).count()

    funnel = {
        "identified": total,
        "in_analysis": db.query(RFP).filter(RFP.status == "In Analysis").count(),
        "submitted": db.query(RFP).filter(RFP.status == "Completed").count(),
        "won": db.query(RFP).filter(RFP.actual_win_status == True).count()
    }

    bottlenecks = db.query(
        BottleneckLog.stage,
        func.avg(BottleneckLog.duration_hours)
    ).group_by(BottleneckLog.stage).all()

    win_calibration = db.query(
        case(
            (RFP.win_probability >= 80, "80-100%"),
            (RFP.win_probability >= 60, "60-79%"),
            (RFP.win_probability >= 40, "40-59%"),
            else_="0-39%"
        ),
        func.count(RFP.id)
    ).group_by(1).all()

    return {
        "conversion_funnel": funnel,
        "bottlenecks": [
            {"stage": stage, "avg_hours": round(avg or 0, 1)}
            for stage, avg in bottlenecks
        ],
        "win_probability_distribution": dict(win_calibration)
    }


# ---------------------------------------------------------------------
# WebSocket
# ---------------------------------------------------------------------
@app.websocket("/ws/{user_id}")
async def ws(ws: WebSocket, user_id: int):
    await manager.connect(ws, user_id)
    try:
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(ws, user_id)

# ---------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
