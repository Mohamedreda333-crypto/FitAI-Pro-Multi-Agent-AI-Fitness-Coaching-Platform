from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from backend.core.database import get_db
from backend.models.db_models import AnalyticsEvent, User, Plan

router = APIRouter()

@router.get("/dashboard/stats")
async def get_stats(db: Session = Depends(get_db)):
    agent_counts = db.query(AnalyticsEvent.agent_name, func.count(AnalyticsEvent.id).label("count")).group_by(AnalyticsEvent.agent_name).all()
    token_usage = db.query(func.date(AnalyticsEvent.created_at).label("date"),
        func.sum(AnalyticsEvent.input_tokens + AnalyticsEvent.output_tokens).label("tokens")
    ).group_by(func.date(AnalyticsEvent.created_at)).order_by(func.date(AnalyticsEvent.created_at)).limit(7).all()
    thumbs_up = db.query(func.count(AnalyticsEvent.id)).filter(AnalyticsEvent.feedback == "thumbs_up").scalar() or 0
    thumbs_down = db.query(func.count(AnalyticsEvent.id)).filter(AnalyticsEvent.feedback == "thumbs_down").scalar() or 0
    return {
        "agent_frequency": {r.agent_name: r.count for r in agent_counts},
        "token_timeline": [{"date": str(r.date), "tokens": int(r.tokens or 0)} for r in token_usage],
        "rag_feedback": {"thumbs_up": thumbs_up, "thumbs_down": thumbs_down,
                         "accuracy_pct": round(thumbs_up / max(thumbs_up + thumbs_down, 1) * 100, 1)},
        "summary": {
            "total_users": db.query(func.count(User.id)).scalar() or 0,
            "total_plans": db.query(func.count(Plan.id)).scalar() or 0,
            "total_requests": db.query(func.count(AnalyticsEvent.id)).scalar() or 0,
            "avg_latency_ms": round(db.query(func.avg(AnalyticsEvent.latency_ms)).scalar() or 0, 0),
        }
    }

@router.post("/dashboard/feedback/{event_id}")
async def submit_feedback(event_id: int, feedback: str, db: Session = Depends(get_db)):
    event = db.query(AnalyticsEvent).filter(AnalyticsEvent.id == event_id).first()
    if event:
        event.feedback = feedback
        db.commit()
    return {"status": "ok"}
