from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from backend.core.config import get_settings

settings = get_settings()

ROUTING_PROMPT = """You are a routing agent for an AI Fitness Platform.
Analyze the user message and return EXACTLY one label:

- fitness_plan    -> user wants workout/exercise/training plan
- nutrition_plan  -> user wants diet/meal/food/nutrition plan
- motivation      -> user wants motivation, encouragement, video, inspiration
- rag_question    -> user asks a general fitness/health question
- unknown         -> does not fit any category

User message: {message}

Return ONLY the label, nothing else."""

async def route_request(user_message: str) -> str:
    try:
        if settings.openai_api_key and settings.openai_api_key != "sk-your-key-here":
            llm = ChatOpenAI(model="gpt-4o-mini", api_key=settings.openai_api_key, temperature=0)
        elif settings.groq_api_key and settings.groq_api_key != "gsk_your-key-here":
            llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=settings.groq_api_key, temperature=0)
        else:
            # Fallback: simple keyword routing when no API key set
            msg = user_message.lower()
            if any(w in msg for w in ["تمرين","workout","exercise","تدريب","رياضة"]):
                return "fitness_plan"
            elif any(w in msg for w in ["اكل","diet","غذاء","وجبة","سعرة","nutrition"]):
                return "nutrition_plan"
            elif any(w in msg for w in ["حفز","motivation","شجع","فيديو","video"]):
                return "motivation"
            else:
                return "rag_question"

        response = await llm.ainvoke([
            SystemMessage(content="You are a routing classifier. Return only the label."),
            HumanMessage(content=ROUTING_PROMPT.format(message=user_message))
        ])
        label = response.content.strip().lower()
        valid = {"fitness_plan", "nutrition_plan", "motivation", "rag_question", "unknown"}
        return label if label in valid else "unknown"
    except Exception:
        return "rag_question"
