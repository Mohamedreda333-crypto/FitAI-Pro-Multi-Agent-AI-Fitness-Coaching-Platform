from celery import Celery
from backend.core.config import get_settings

settings = get_settings()

celery_app = Celery("fitness_tasks", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(task_serializer="json", accept_content=["json"],
    result_serializer="json", timezone="Africa/Cairo", enable_utc=True)

@celery_app.task(bind=True, max_retries=3, default_retry_delay=60)
def generate_video_task(self, video_type: str, script: str, user_id: int):
    import asyncio
    from backend.agents.motivation_agent import generate_video
    try:
        loop = asyncio.new_event_loop()
        result = loop.run_until_complete(generate_video(video_type, script))
        loop.close()
        return result
    except Exception as exc:
        raise self.retry(exc=exc)

@celery_app.task
def send_weekly_plan_email(user_id: int, plan_content: str, email: str):
    import smtplib
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    msg = MIMEMultipart("alternative")
    msg["Subject"] = "خطة التمرين الأسبوعية 💪"
    msg["From"] = settings.smtp_user
    msg["To"] = email
    msg.attach(MIMEText(f"<div dir='rtl'><h2>خطة التمرين</h2><pre>{plan_content}</pre></div>", "html", "utf-8"))
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port) as s:
        s.starttls()
        s.login(settings.smtp_user, settings.smtp_pass)
        s.send_message(msg)
