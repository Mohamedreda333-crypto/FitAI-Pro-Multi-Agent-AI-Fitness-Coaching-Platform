from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from backend.core.database import get_db
from backend.graph.agent_graph import agent_graph, FitnessState

router = APIRouter()

class PlanRequest(BaseModel):
    user_id: Optional[int] = 1
    force_regenerate: bool = False

@router.post("/generate-plan")
async def generate_plan(request: PlanRequest, db: Session = Depends(get_db)):
    state: FitnessState = {
        "user_message": "اعمل لي خطة تمرين أسبوعية", "user_name": "مستخدم",
        "user_id": request.user_id, "weight_kg": 75, "height_cm": 175,
        "age": 25, "gender": "male", "activity_level": "moderate", "goal": "general_fitness",
        "dietary_restrictions": None, "intent": None, "rag_context": None,
        "response_text": None, "plan_data": None, "video_data": None,
        "sources": None, "tokens_used": None, "model_used": None, "error": None,
    }
    final = await agent_graph.ainvoke(state)
    return {"status": "success", "plan": final.get("plan_data"), "user_email": "user@example.com",
            "user_phone": "+201234567890", "plan_summary": final.get("response_text", "")}
