import httpx
import asyncio
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from backend.core.config import get_settings
from typing import Optional

settings = get_settings()

MOTIVATION_SYSTEM_PROMPT = """أنت مدرب لياقة بدنية متحمس.
تكلم فقط بالعربية الفصحى أو العامية المصرية.
ممنوع استخدام أي حروف أو كلمات من لغات أخرى غير العربية.
جمل قصيرة ومباشرة ومحفزة."""

async def generate_motivation_message(user_name: str, goal: str, progress_note: Optional[str] = None) -> str:
    try:
        if settings.groq_api_key and settings.groq_api_key != "gsk_your-key-here":
            llm = ChatGroq(model="llama-3.3-70b-versatile", api_key=settings.groq_api_key, temperature=0.9, max_tokens=250)
        elif settings.openai_api_key and settings.openai_api_key != "sk-your-key-here":
            llm = ChatOpenAI(model="gpt-3.5-turbo", api_key=settings.openai_api_key, temperature=0.9)
        else:
            return f"يلا يا {user_name}! إنت قادر تحقق هدفك! استمر ولا توقف! 💪🔥"

        prompt = f"اكتب رسالة تحفيزية قصيرة لـ {user_name} هدفه {goal}. باللهجة المصرية، 3-4 جمل بس."
        if progress_note:
            prompt += f" ملاحظة: {progress_note}"

        response = await llm.ainvoke([
            SystemMessage(content=MOTIVATION_SYSTEM_PROMPT),
            HumanMessage(content=prompt)
        ])
        return response.content
    except Exception:
        return f"يلا يا {user_name}! إنت قادر تحقق هدفك! استمر ولا توقف! 💪🔥"

async def generate_video(video_type: str, script: str) -> dict:
    if settings.heygen_api_key == "mock-key" or not settings.heygen_api_key:
        return _get_mock_video(video_type)
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://api.heygen.com/v1/video.generate",
                headers={"X-Api-Key": settings.heygen_api_key, "Content-Type": "application/json"},
                json={"video_inputs": [{"character": {"type": "avatar", "avatar_id": settings.heygen_avatar_id},
                      "voice": {"type": "text", "input_text": script}}],
                      "dimension": {"width": 1280, "height": 720}}
            )
            if response.status_code != 200:
                return _get_mock_video(video_type)
            video_id = response.json()["data"]["video_id"]
            for _ in range(24):
                await asyncio.sleep(5)
                s = await client.get(f"https://api.heygen.com/v1/video.status/{video_id}",
                                     headers={"X-Api-Key": settings.heygen_api_key})
                d = s.json()["data"]
                if d["status"] == "completed":
                    return {"url": d["video_url"], "source": "heygen"}
        return _get_mock_video(video_type)
    except Exception:
        return _get_mock_video(video_type)

def _get_mock_video(video_type: str) -> dict:
    videos = {"workout": "/videos/workout.mp4", "diet": "/videos/diet.mp4", "motivation": "/videos/motivation.mp4"}
    return {"url": videos.get(video_type, "/videos/motivation.mp4"), "source": "mock"}