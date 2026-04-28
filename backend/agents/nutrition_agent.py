from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from backend.core.config import get_settings
from typing import Optional
import json

settings = get_settings()

NUTRITION_SYSTEM_PROMPT = """You are a certified nutritionist. Generate a personalized weekly meal plan.
Respond in JSON:
{
  "daily_calories": 2000,
  "macros": {"protein_g": 150, "carbs_g": 200, "fat_g": 67},
  "meal_plan": [
    {"day": "Monday", "meals": [
      {"name": "Breakfast", "time": "8:00 AM", "foods": ["2 eggs", "toast"], "calories": 400}
    ]}
  ],
  "hydration": "Drink 3L water daily",
  "supplements": [],
  "foods_to_avoid": []
}"""

async def generate_nutrition_plan(
    user_message: str, weight_kg: float = 70, height_cm: float = 170,
    age: int = 25, gender: str = "male", activity_level: str = "moderate",
    goal: str = "weight_loss", dietary_restrictions: Optional[list] = None,
    rag_context: Optional[str] = None,
) -> dict:
    try:
        if settings.openai_api_key and settings.openai_api_key != "sk-your-key-here":
            llm = ChatOpenAI(model="gpt-3.5-turbo", api_key=settings.openai_api_key, temperature=0.6)
            model_name = "gpt-3.5-turbo"
        else:
            llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=settings.groq_api_key, temperature=0.6)
            model_name = "llama-3.3-70b"

        if gender == "male":
            bmr = 88.36 + (13.4 * weight_kg) + (4.8 * height_cm) - (5.7 * age)
        else:
            bmr = 447.6 + (9.2 * weight_kg) + (3.1 * height_cm) - (4.3 * age)
        multipliers = {"sedentary":1.2,"light":1.375,"moderate":1.55,"active":1.725,"very_active":1.9}
        tdee = round(bmr * multipliers.get(activity_level, 1.55))

        profile = f"""User: weight={weight_kg}kg height={height_cm}cm age={age} gender={gender} TDEE~{tdee}cal goal={goal}
Restrictions: {dietary_restrictions or 'none'}
Request: {user_message}"""
        if rag_context:
            profile += f"\n\nResearch:\n{rag_context}"

        response = await llm.ainvoke([
            SystemMessage(content=NUTRITION_SYSTEM_PROMPT),
            HumanMessage(content=profile)
        ])
        content = response.content.strip()
        if "```" in content:
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
        content = content.strip()
        plan = json.loads(content)

    except Exception as e:
        plan = {"daily_calories": 2000, "error": str(e), "meal_plan": []}
        tdee = 2000
        model_name = "unknown"

    return {"plan": plan, "tdee": tdee, "model_used": model_name}
