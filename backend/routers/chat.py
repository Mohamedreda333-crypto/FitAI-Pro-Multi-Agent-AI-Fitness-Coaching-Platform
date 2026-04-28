from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import time

from backend.core.database import get_db
from backend.graph.agent_graph import agent_graph, FitnessState
from backend.models.db_models import AnalyticsEvent, Plan, Video

router = APIRouter()

class ChatRequest(BaseModel):
    message: str
    user_id: Optional[int] = None
    user_name: str = "مستخدم"
    weight_kg: Optional[float] = None
    height_cm: Optional[float] = None
    age: Optional[int] = None
    gender: Optional[str] = "male"
    activity_level: Optional[str] = "moderate"
    goal: Optional[str] = "general_fitness"
    dietary_restrictions: Optional[list] = None

class ChatResponse(BaseModel):
    response_text: str
    intent: Optional[str] = None
    plan_data: Optional[dict] = None
    video_data: Optional[dict] = None
    sources: Optional[list] = None
    model_used: Optional[str] = None
    processing_time_ms: int

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, db: Session = Depends(get_db)):
    start = time.time()
    initial_state: FitnessState = {
        "user_message": request.message, "user_name": request.user_name,
        "user_id": request.user_id, "weight_kg": request.weight_kg,
        "height_cm": request.height_cm, "age": request.age, "gender": request.gender,
        "activity_level": request.activity_level, "goal": request.goal,
        "dietary_restrictions": request.dietary_restrictions,
        "intent": None, "rag_context": None, "response_text": None,
        "plan_data": None, "video_data": None, "sources": None,
        "tokens_used": None, "model_used": None, "error": None,
    }
    try:
        final_state = await agent_graph.ainvoke(initial_state)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {str(e)}")

    ms = int((time.time() - start) * 1000)

    db.add(AnalyticsEvent(
        user_id=request.user_id,
        agent_name=final_state.get("intent", "unknown"),
        input_tokens=len(request.message.split()) * 2,
        output_tokens=final_state.get("tokens_used") or 0,
        latency_ms=ms, success=True,
    ))

    if final_state.get("plan_data") and request.user_id:
        import json
        db.add(Plan(
            user_id=request.user_id, plan_type=final_state.get("intent", "unknown"),
            content=json.dumps(final_state["plan_data"], ensure_ascii=False),
            agent_used=final_state.get("model_used", "unknown"), tokens_used=final_state.get("tokens_used") or 0,
        ))

    if final_state.get("video_data"):
        db.add(Video(
            user_id=request.user_id, video_type=final_state.get("intent", "motivation"),
            url=final_state["video_data"].get("url"),
            source=final_state["video_data"].get("source", "mock"), status="ready",
        ))
    db.commit()

    return ChatResponse(
        response_text=final_state.get("response_text") or "آسف، لم أستطع معالجة طلبك. حاول مرة أخرى.",
        intent=final_state.get("intent"), plan_data=final_state.get("plan_data"),
        video_data=final_state.get("video_data"), sources=final_state.get("sources"),
        model_used=final_state.get("model_used"), processing_time_ms=ms,
    )
