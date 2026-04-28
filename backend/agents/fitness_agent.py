from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from backend.core.config import get_settings
from typing import Optional
import json

settings = get_settings()

FITNESS_SYSTEM_PROMPT = """You are an expert personal trainer. Generate a detailed weekly workout plan.
Always respond in JSON format:
{
  "plan_name": "...",
  "duration_weeks": 4,
  "weekly_schedule": [
    {
      "day": "Monday",
      "focus": "...",
      "exercises": [
        {"name": "...", "sets": 3, "reps": "10-12", "rest_seconds": 60, "notes": "..."}
      ],
      "duration_minutes": 45
    }
  ],
  "general_tips": ["..."],
  "progression": "..."
}"""

async def generate_fitness_plan(
    user_message: str, weight_kg: float = 70, height_cm: float = 170,
    age: int = 25, gender: str = "male", activity_level: str = "moderate",
    goal: str = "general_fitness", rag_context: Optional[str] = None,
) -> dict:
    try:
        if settings.openai_api_key and settings.openai_api_key != "sk-your-key-here":
            llm = ChatOpenAI(model="gpt-4o", api_key=settings.openai_api_key, temperature=0.7)
            model_name = "gpt-4o"
        else:
            llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=settings.groq_api_key, temperature=0.7)
            model_name = "llama-3.3-70b"
            

        height_m = height_cm / 100
        bmi = round(weight_kg / (height_m ** 2), 1)

        profile = f"""User: weight={weight_kg}kg height={height_cm}cm BMI={bmi} age={age} gender={gender} activity={activity_level} goal={goal}
Request: {user_message}"""
        if rag_context:
            profile += f"\n\nResearch Context:\n{rag_context}"

        response = await llm.ainvoke([
            SystemMessage(content=FITNESS_SYSTEM_PROMPT),
            HumanMessage(content=profile)
        ])

        content = response.content.strip()
        if "```" in content:
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        plan = json.loads(content)

    except json.JSONDecodeError:
        plan = {"plan_name": "General Fitness Plan", "weekly_schedule": [], "general_tips": ["Stay consistent!", "Rest well."]}
    except Exception as e:
        plan = {"plan_name": "Fitness Plan", "error": str(e), "weekly_schedule": []}

    return {"plan": plan, "tokens_used": 0, "model_used": model_name if 'model_name' in dir() else "unknown"}
