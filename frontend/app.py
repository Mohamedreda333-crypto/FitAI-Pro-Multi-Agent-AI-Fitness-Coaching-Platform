import streamlit as st
import requests
import os
import base64
import json
from io import BytesIO

import arabic_reshaper
from bidi.algorithm import get_display
import streamlit.components.v1 as components

st.set_page_config(
    page_title="FitAI Pro - مدرب اللياقة الذكي",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_BASE = os.getenv("API_BASE", "http://localhost:8000/api/v1")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Tajawal:wght@300;400;500;700;900&family=Bebas+Neue&display=swap');
* { font-family: 'Tajawal', sans-serif; }
input[type="number"], input[type="text"] {
    color: #000000 !important; background-color: #ffffff !important;
    -webkit-text-fill-color: #000000 !important;
}
[data-baseweb="select"] span, [data-baseweb="select"] div {
    color: #000000 !important; -webkit-text-fill-color: #000000 !important;
    background-color: #ffffff !important;
}
.stApp { background: linear-gradient(135deg,#0a0a0a 0%,#1a1a2e 50%,#0a0a0a 100%); min-height:100vh; }
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#0d0d1a 0%,#1a1a2e 100%) !important;
    border-right: 1px solid #FFD700 !important;
}
section[data-testid="stSidebar"] label { color:#ffffff !important; }
.hero-title {
    font-family:'Bebas Neue',sans-serif; font-size:4rem;
    background:linear-gradient(135deg,#FFD700,#FFA500,#FF6B35);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
    text-align:center; letter-spacing:3px;
    animation:glow 2s ease-in-out infinite alternate; margin:0;
}
@keyframes glow { from{filter:drop-shadow(0 0 5px #FFD700);} to{filter:drop-shadow(0 0 20px #FFA500);} }
.hero-subtitle { color:#aaaaaa; text-align:center; font-size:1.1rem; margin-top:0.5rem; }
.feature-card {
    background:linear-gradient(135deg,rgba(255,215,0,0.05),rgba(255,165,0,0.02));
    border:1px solid rgba(255,215,0,0.2); border-radius:16px; padding:1.5rem;
    text-align:center; transition:all 0.3s ease;
}
.feature-card:hover { border-color:#FFD700; transform:translateY(-5px); box-shadow:0 10px 30px rgba(255,215,0,0.2); }
.feature-icon  { font-size:2.5rem; margin-bottom:0.5rem; }
.feature-title { color:#FFD700; font-weight:700; font-size:1rem; margin-bottom:0.3rem; }
.feature-desc  { color:#888; font-size:0.85rem; }
.login-card {
    background:linear-gradient(135deg,rgba(255,215,0,0.08),rgba(26,26,46,0.9));
    border:1px solid rgba(255,215,0,0.3); border-radius:24px; padding:3rem;
    max-width:450px; margin:2rem auto; box-shadow:0 20px 60px rgba(0,0,0,0.5);
}
.stTextInput input {
    background:#ffffff !important; border:1px solid rgba(255,215,0,0.3) !important;
    border-radius:12px !important; color:#000000 !important;
    -webkit-text-fill-color:#000000 !important; padding:0.8rem 1rem !important; font-size:1rem !important;
}
.stButton button {
    background:linear-gradient(135deg,#FFD700,#FFA500) !important; color:#000000 !important;
    border:none !important; border-radius:12px !important; padding:0.8rem 2rem !important;
    font-size:1.1rem !important; font-weight:700 !important; width:100% !important; transition:all 0.3s ease !important;
}
.stButton button:hover { transform:translateY(-2px) !important; box-shadow:0 10px 30px rgba(255,215,0,0.4) !important; }
.stat-card {
    background:linear-gradient(135deg,rgba(255,215,0,0.1),rgba(0,0,0,0.3));
    border:1px solid rgba(255,215,0,0.2); border-radius:16px; padding:1.5rem; text-align:center;
}
.stat-number { font-size:2.5rem; font-weight:900; color:#FFD700; }
.stat-label  { color:#888; font-size:0.85rem; }
.chat-message-user {
    background:linear-gradient(135deg,rgba(255,215,0,0.15),rgba(255,165,0,0.1));
    border:1px solid rgba(255,215,0,0.2); border-radius:16px 16px 4px 16px;
    padding:1rem 1.5rem; margin:0.5rem 0; color:white;
}
.chat-message-bot {
    background:linear-gradient(135deg,rgba(26,26,46,0.8),rgba(13,13,26,0.9));
    border:1px solid rgba(255,255,255,0.1); border-radius:16px 16px 16px 4px;
    padding:1rem 1.5rem; margin:0.5rem 0; color:#dddddd;
}
div[data-testid="stTabs"] button { color:#888 !important; font-size:1rem !important; }
div[data-testid="stTabs"] button[aria-selected="true"] { color:#FFD700 !important; border-bottom:2px solid #FFD700 !important; }
.divider-gold { height:1px; background:linear-gradient(90deg,transparent,#FFD700,transparent); margin:1.5rem 0; }
label { color:#cccccc !important; }
p     { color:#cccccc; }
h1, h2, h3 { color:#FFD700 !important; }
</style>
""", unsafe_allow_html=True)

if "logged_in" not in st.session_state: st.session_state.logged_in = False
if "user_name" not in st.session_state: st.session_state.user_name = ""


def _ar(text: str) -> str:
    reshaped = arabic_reshaper.reshape(str(text))
    return get_display(reshaped)


def show_avatar(weight_kg=75.0, height_cm=175.0, age=25,
                goal="weight_loss", gender="male", height_px=520):
    html_path = os.path.join(os.path.dirname(__file__), "avatar_3d.html")
    if not os.path.exists(html_path):
        st.error("❌ ملف avatar_3d.html مش موجود — حطه جنب app.py في frontend/")
        return
    with open(html_path, "r", encoding="utf-8") as f:
        html_code = f.read()
    config_js = f"""
    <script>
    window._FITAI_CONFIG = {{weight:{weight_kg},height:{height_cm},age:{age},goal:"{goal}",gender:"{gender}"}};
    document.addEventListener('DOMContentLoaded', function() {{
        if (typeof CONFIG !== 'undefined') {{
            Object.assign(CONFIG, window._FITAI_CONFIG);
            if (typeof updateInfoPanel === 'function') updateInfoPanel();
            if (typeof rebuildAvatar  === 'function') rebuildAvatar();
        }}
    }});
    </script>"""
    html_code = html_code.replace("</body>", config_js + "</body>")
    components.html(html_code, height=height_px, scrolling=False)


def generate_pdf(plan_data, user_name, plan_type,
                 weight_kg=0.0, height_cm=0.0, age=0, goal=""):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle
        from reportlab.platypus import (SimpleDocTemplate, Paragraph,
                                        Spacer, HRFlowable, Table, TableStyle)
        from reportlab.lib import colors
        from reportlab.lib.units import cm
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont

        FONT_CANDIDATES = [
            "/app/fonts/NotoNaskhArabic-Regular.ttf",
            os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "fonts", "NotoNaskhArabic-Regular.ttf"),
        ]
        arabic_font = None
        for fp in FONT_CANDIDATES:
            if os.path.exists(fp):
                pdfmetrics.registerFont(TTFont("ArabicFont", fp))
                arabic_font = "ArabicFont"
                break
        if arabic_font is None:
            raise Exception("No Arabic font — ضع NotoNaskhArabic-Regular.ttf في frontend/fonts/")

        GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
        if GROQ_API_KEY and GROQ_API_KEY != "gsk_your-key-here":
            try:
                import groq
                client = groq.Groq(api_key=GROQ_API_KEY)
                prompt = f"""انت مدرب لياقة بدنية محترف.
البيانات: {json.dumps(plan_data, ensure_ascii=False, indent=2)}
اكتب تقرير لياقة شخصي بالعربية لـ ({user_name}).
## ملخص تنفيذي
## الخطة التفصيلية
- نقاط
## نصائح عملية
- نصائح
## كلمة تحفيزية
عربية فقط، بدون JSON."""
                resp        = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=1200)
                report_text = resp.choices[0].message.content.strip()
            except Exception as e:
                report_text = f"## ملخص تنفيذي\nتعذر الاتصال: {e}"
        else:
            hh = height_cm / 100 if height_cm else 1
            bv = round(weight_kg / (hh**2), 1) if weight_kg and height_cm else 0
            report_text = f"""## ملخص تنفيذي
مؤشر كتلة الجسم هو {bv}. يمكنك تحقيق هدفك بخطة منتظمة.

## الخطة التفصيلية
- تمرن 3 مرات في الاسبوع
- ركز على تمارين القوة والكارديو
- تابع السعرات الحرارية اليومية
- خصص يوما للراحة بين كل جلستين

## نصائح عملية
- ابدا بتمارين بسيطة وزد الشدة تدريجيا
- اشرب 2 الى 3 لتر ماء يوميا
- نم 7 الى 8 ساعات كل ليلة

## كلمة تحفيزية
كل خطوة صغيرة تقربك من هدفك، استمر فالنتائج قادمة."""

        buffer = BytesIO()
        doc    = SimpleDocTemplate(buffer, pagesize=A4,
                                   rightMargin=2.2*cm, leftMargin=2.2*cm,
                                   topMargin=2*cm, bottomMargin=2*cm)
        GOLD  = colors.HexColor("#B8860B"); GOLDF = colors.HexColor("#FFD700")
        LGRAY = colors.HexColor("#888888"); BLACK = colors.HexColor("#111111")
        CREAM = colors.HexColor("#f9f6ee"); DARK  = colors.HexColor("#1a1a2e")
        WARN  = colors.HexColor("#aa8800")

        def sty(name, **kw):
            return ParagraphStyle(name, fontName=arabic_font, **kw)

        S_title   = sty("T",  fontSize=24, spaceAfter=4,   alignment=1, textColor=GOLD,  leading=30)
        S_sub     = sty("Su", fontSize=11, spaceAfter=16,  alignment=1, textColor=LGRAY, leading=16)
        S_section = sty("Se", fontSize=13, spaceBefore=16, spaceAfter=8,  textColor=GOLD, leading=22)
        S_body    = sty("B",  fontSize=11, spaceAfter=6,   textColor=BLACK, leading=20)
        S_bullet  = sty("Bu", fontSize=11, spaceAfter=5,   textColor=BLACK, leading=20, leftIndent=14)
        S_footer  = sty("F",  fontSize=8,  alignment=1,    textColor=LGRAY, leading=13)
        S_warn    = sty("W",  fontSize=8,  alignment=1,    textColor=WARN,  leading=12)

        e = []
        e.append(Spacer(1, 6))
        e.append(Paragraph("FitAI Pro", S_title))
        e.append(Paragraph(_ar(f"تقرير {plan_type} الشخصي"), S_sub))
        e.append(HRFlowable(width="100%", thickness=2, color=GOLDF, spaceAfter=12))

        hm      = height_cm / 100 if height_cm else 1
        bmi_val = round(weight_kg / (hm**2), 1) if weight_kg and height_cm else 0
        bmi_cat = ("نحيل" if bmi_val < 18.5 else "طبيعي" if bmi_val < 25
                   else "زيادة وزن" if bmi_val < 30 else "سمنة")
        goal_ar = {"weight_loss":"خسارة الوزن","muscle_gain":"بناء العضلات",
                   "maintenance":"الحفاظ على الوزن","general_fitness":"لياقة عامة"}.get(goal, goal)

        def ac(t): return _ar(str(t))

        tbl_data = [
            [ac("الاسم"), ac(user_name),          ac("BMI"),   ac(f"{bmi_val} ({bmi_cat})")],
            [ac("الوزن"), ac(f"{weight_kg} كجم"), ac("الطول"), ac(f"{height_cm} سم")],
            [ac("العمر"), ac(f"{age} سنة"),        ac("الهدف"), ac(goal_ar)],
        ]
        tbl = Table(tbl_data, colWidths=[3*cm, 5.5*cm, 3*cm, 5.5*cm])
        tbl.setStyle(TableStyle([
            ("FONTNAME",(0,0),(-1,-1),arabic_font),("FONTSIZE",(0,0),(-1,-1),10),
            ("ALIGN",(0,0),(-1,-1),"CENTER"),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
            ("BACKGROUND",(0,0),(0,-1),DARK),("BACKGROUND",(2,0),(2,-1),DARK),
            ("BACKGROUND",(1,0),(1,-1),CREAM),("BACKGROUND",(3,0),(3,-1),CREAM),
            ("TEXTCOLOR",(0,0),(0,-1),GOLDF),("TEXTCOLOR",(2,0),(2,-1),GOLDF),
            ("TEXTCOLOR",(1,0),(1,-1),BLACK),("TEXTCOLOR",(3,0),(3,-1),BLACK),
            ("GRID",(0,0),(-1,-1),0.5,colors.HexColor("#dddddd")),
            ("TOPPADDING",(0,0),(-1,-1),8),("BOTTOMPADDING",(0,0),(-1,-1),8),
        ]))
        e.append(tbl); e.append(Spacer(1,14))
        e.append(HRFlowable(width="100%",thickness=0.6,color=colors.HexColor("#dddddd"),spaceAfter=6))

        for raw in report_text.split("\n"):
            line = raw.strip()
            if not line: e.append(Spacer(1,4)); continue
            if line.startswith("##"): e.append(Paragraph(_ar(f"◆  {line.lstrip('#').strip()}"),S_section)); continue
            if line.startswith("#"):  e.append(Paragraph(_ar(line.lstrip("#").strip()),S_section)); continue
            if line.startswith(("-","•","*")):
                e.append(Paragraph(_ar(f"  •  {line.lstrip('-•* ').replace('**','').strip()}"),S_bullet)); continue
            if len(line)>2 and line[0].isdigit() and line[1] in ".-":
                e.append(Paragraph(_ar(f"  {line[0]}.  {line[2:].replace('**','').strip()}"),S_bullet)); continue
            e.append(Paragraph(_ar(line.replace("**","")),S_body))

        e.append(Spacer(1,20))
        e.append(HRFlowable(width="100%",thickness=1.5,color=GOLDF,spaceAfter=8))
        e.append(Paragraph(_ar("تم انشاء هذا التقرير بواسطة FitAI Pro 2026 | مدعوم بـ Groq و LangChain"),S_footer))
        e.append(Spacer(1,4))
        e.append(Paragraph(_ar("هذا التقرير للاغراض التوجيهية فقط. استشر طبيبك قبل البدء في اي برنامج رياضي."),S_warn))
        doc.build(e); buffer.seek(0)
        return buffer.getvalue()
    except Exception as ex:
        st.error(f"خطأ في إنشاء PDF: {ex}")
        return None


def show_landing():
    st.markdown("""
    <div style='text-align:center;padding:3rem 0 1rem;'>
        <div class='hero-title'>💪 FitAI Pro</div>
        <div class='hero-subtitle'>مدرب اللياقة الذكي المدعوم بالذكاء الاصطناعي</div>
    </div>""", unsafe_allow_html=True)
    st.markdown("<div class='divider-gold'></div>", unsafe_allow_html=True)

    for col,(icon,title,desc) in zip(st.columns(4),[
        ("🏋️","خطط تمرين","خطط مخصصة لهدفك"),
        ("🥗","تغذية ذكية","وجبات صحية ومتوازنة"),
        ("📸","تحليل الجسم","AI يحلل جسمك"),
        ("🔥","تحفيز يومي","طاقة وحماس كل يوم"),
    ]):
        with col:
            st.markdown(f"""
            <div class='feature-card'>
                <div class='feature-icon'>{icon}</div>
                <div class='feature-title'>{title}</div>
                <div class='feature-desc'>{desc}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div class='login-card'>
        <h2 style='text-align:center;color:#FFD700;margin-bottom:0.3rem;'>🚀 ابدأ رحلتك</h2>
        <p style='text-align:center;color:#888;margin-bottom:2rem;'>سجّل دخولك وابدأ التحول</p>
    """, unsafe_allow_html=True)
    with st.form("login_form"):
        name = st.text_input("👤 اسمك", placeholder="اكتب اسمك هنا...")
        if st.form_submit_button("🔥 ابدأ دلوقتي!"):
            if name.strip():
                st.session_state.logged_in = True
                st.session_state.user_name = name.strip()
                st.rerun()
            else:
                st.error("اكتب اسمك الأول!")
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("<div class='divider-gold'></div>", unsafe_allow_html=True)
    st.markdown("<div style='text-align:center;color:#555;font-size:0.8rem;padding:1rem;'>"
                "FitAI Pro © 2026 | مدعوم بـ Groq & LangChain</div>", unsafe_allow_html=True)


def show_app():
    user_name = st.session_state.user_name

    with st.sidebar:
        st.markdown(f"<h2 style='color:#FFD700;text-align:center;'>👋 {user_name}</h2>",
                    unsafe_allow_html=True)
        st.markdown("<div class='divider-gold'></div>", unsafe_allow_html=True)
        weight_kg      = st.number_input("⚖️ الوزن (كجم)",  30.0,  300.0, 75.0,  0.5)
        height_cm      = st.number_input("📏 الطول (سم)",   100.0, 250.0, 175.0, 0.5)
        age            = st.number_input("🎂 العمر",         10,    100,   25)
        gender         = st.selectbox("👤 الجنس", ["male","female"],
                             format_func=lambda x:"ذكر 👨" if x=="male" else "أنثى 👩")
        activity_level = st.selectbox("⚡ النشاط",
                             ["sedentary","light","moderate","active","very_active"],
                             format_func=lambda x:{
                                 "sedentary":"خامل 😴","light":"خفيف 🚶","moderate":"متوسط 🏃",
                                 "active":"نشط 💪","very_active":"نشط جداً 🔥"}[x], index=2)
        goal           = st.selectbox("🎯 الهدف",
                             ["weight_loss","muscle_gain","maintenance","general_fitness"],
                             format_func=lambda x:{
                                 "weight_loss":"خسارة الوزن ⬇️","muscle_gain":"بناء العضلات 💪",
                                 "maintenance":"الحفاظ ✅","general_fitness":"لياقة عامة 🏅"}[x])
        st.markdown("<div class='divider-gold'></div>", unsafe_allow_html=True)
        h   = height_cm/100
        bmi = round(weight_kg/(h**2),1)
        cat = ("نحيل 🔵" if bmi<18.5 else "طبيعي ✅" if bmi<25
               else "زيادة وزن 🟡" if bmi<30 else "سمنة 🔴")
        st.markdown(f"""
        <div class='stat-card'>
            <div class='stat-number'>{bmi}</div>
            <div class='stat-label'>مؤشر كتلة الجسم</div>
            <div style='color:#FFD700;font-size:0.9rem;margin-top:0.3rem;'>{cat}</div>
        </div>""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚪 تسجيل خروج"):
            st.session_state.logged_in = False
            st.rerun()

    tab1, tab2, tab3, tab4 = st.tabs([
        "💬 المحادثة", "📸 تحليل الجسم", "📊 لوحة التحكم", "🤖 المدرب 3D"
    ])

    # ── Tab 1: Chat ──────────────────────────────────────────────────────────
    with tab1:
        st.markdown("<h1 style='text-align:center;'>💪 مدرب اللياقة الذكي</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center;color:#888;'>اسألني عن التمارين، التغذية، أو اطلب تحفيزاً!</p>", unsafe_allow_html=True)
        st.markdown("<div class='divider-gold'></div>", unsafe_allow_html=True)

        if "messages" not in st.session_state:
            st.session_state.messages = [
                {"role":"assistant","content":f"أهلاً {user_name}! أنا مدربك الذكي، كيف أقدر أساعدك النهارده؟ 🏋️"}]

        for msg in st.session_state.messages:
            css  = "chat-message-user" if msg["role"]=="user" else "chat-message-bot"
            icon = "👤" if msg["role"]=="user" else "🤖"
            st.markdown(f"<div class='{css}'><strong>{icon}</strong> {msg['content']}</div>",
                        unsafe_allow_html=True)
            if msg.get("plan_data"):
                with st.expander("📋 عرض الخطة - JSON"):
                    st.json(msg["plan_data"])
                with st.spinner("📄 جاري إنشاء PDF..."):
                    pdf_bytes = generate_pdf(
                        msg["plan_data"], user_name, "اللياقة",
                        weight_kg=weight_kg, height_cm=height_cm, age=int(age), goal=goal)
                if pdf_bytes:
                    st.download_button("📥 تحميل تقرير اللياقة PDF",
                                       data=pdf_bytes,
                                       file_name=f"fitness_report_{user_name}.pdf",
                                       mime="application/pdf",
                                       key=f"dl_{id(msg)}")

        if user_input := st.chat_input("💬 اكتب رسالتك هنا..."):
            st.session_state.messages.append({"role":"user","content":user_input})
            with st.spinner("🤔 بفكر..."):
                try:
                    resp = requests.post(f"{API_BASE}/chat", json={
                        "message":user_input,"user_name":user_name,
                        "weight_kg":weight_kg,"height_cm":height_cm,"age":int(age),
                        "gender":gender,"activity_level":activity_level,"goal":goal,
                    }, timeout=90)
                    data = resp.json()
                    st.session_state.messages.append({
                        "role":"assistant","content":data["response_text"],
                        "plan_data":data.get("plan_data")})
                    st.rerun()
                except Exception as ex:
                    st.error(f"❌ خطأ في الاتصال بالسيرفر: {ex}")

    # ── Tab 2: Body Analysis ─────────────────────────────────────────────────
    with tab2:
        st.markdown("<h1 style='text-align:center;'>📸 تحليل الجسم بالـ AI</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center;color:#888;'>ارفع صورتك وهنحللها ونديك توصيات مخصصة!</p>", unsafe_allow_html=True)
        st.markdown("<div class='divider-gold'></div>", unsafe_allow_html=True)

        uploaded_file = st.file_uploader("📤 ارفع صورتك هنا", type=["jpg","jpeg","png"])
        if uploaded_file:
            col1, col2 = st.columns([1,2])
            with col1:
                st.image(uploaded_file, caption="صورتك", use_column_width=True)
            with col2:
                if st.button("🔍 حلل الصورة بالـ AI", type="primary"):
                    with st.spinner("🤖 بحلل الصورة..."):
                        try:
                            image_b64    = base64.b64encode(uploaded_file.getvalue()).decode()
                            GROQ_API_KEY = os.getenv("GROQ_API_KEY","")
                            prompt_txt   = (f"انت خبير لياقة. حلل الصورة وقدم:\n"
                                            f"1. نسبة الدهون التقريبية\n2. نوع الجسم\n"
                                            f"3. اهم 3 توصيات للتمرين\n4. اهم 3 توصيات للتغذية\n"
                                            f"الوزن {weight_kg}كجم، الطول {height_cm}سم، العمر {age}، الهدف: {goal}\n"
                                            f"رد بالعربية.")
                            if GROQ_API_KEY and GROQ_API_KEY != "gsk_your-key-here":
                                import groq
                                client   = groq.Groq(api_key=GROQ_API_KEY)
                                response = client.chat.completions.create(
                                    model="meta-llama/llama-4-scout-17b-16e-instruct",
                                    messages=[{"role":"user","content":[
                                        {"type":"text","text":prompt_txt},
                                        {"type":"image_url","image_url":{"url":f"data:image/jpeg;base64,{image_b64}"}}
                                    ]}], max_tokens=1000)
                                analysis = response.choices[0].message.content
                            else:
                                h2   = height_cm/100
                                bmi2 = round(weight_kg/(h2**2),1)
                                analysis = f"BMI: {bmi2}\nابدا بتمارين الكارديو\nزود البروتين"
                            st.success("✅ تم التحليل!")
                            st.markdown(analysis)
                            with st.spinner("📄 جاري إنشاء PDF..."):
                                pdf_bytes = generate_pdf(
                                    {"analysis":analysis}, user_name, "تحليل الجسم",
                                    weight_kg=weight_kg, height_cm=height_cm, age=int(age), goal=goal)
                            if pdf_bytes:
                                st.download_button("📥 تحميل تقرير التحليل PDF",
                                                   data=pdf_bytes,
                                                   file_name=f"body_analysis_{user_name}.pdf",
                                                   mime="application/pdf")
                        except Exception as ex:
                            st.error(f"❌ خطأ: {ex}")

    # ── Tab 3: Dashboard ✅ FIXED ────────────────────────────────────────────
    with tab3:
        st.markdown("<h1 style='text-align:center;'>📊 لوحة التحكم</h1>", unsafe_allow_html=True)
        st.markdown("<div class='divider-gold'></div>", unsafe_allow_html=True)
        if st.button("🔄 تحديث البيانات"): st.rerun()

        try:
            import plotly.express as px
            import plotly.graph_objects as go
            stats = requests.get(f"{API_BASE}/dashboard/stats", timeout=10).json()
            s     = stats.get("summary", {})

            # ✅ FIX: correct unpacking
            cols  = st.columns(4)
            items = [
                ("👥 المستخدمون", s.get("total_users",    0)),
                ("📋 الخطط",      s.get("total_plans",    0)),
                ("📨 الطلبات",    s.get("total_requests", 0)),
                ("⚡ الاستجابة",  f"{int(s.get('avg_latency_ms', 0))}ms"),
            ]
            for col, (label, value) in zip(cols, items):
                with col:
                    st.markdown(f"""
                    <div class='stat-card'>
                        <div class='stat-number'>{value}</div>
                        <div class='stat-label'>{label}</div>
                    </div>""", unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            cl, cr = st.columns(2)
            with cl:
                af = stats.get("agent_frequency", {})
                if af:
                    fig = px.bar(x=list(af.keys()), y=list(af.values()),
                                 title="استخدام الوكلاء", color=list(af.values()),
                                 color_continuous_scale=[[0,"#1a1a2e"],[1,"#FFD700"]])
                    fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                                      font_color="#cccccc", title_font_color="#FFD700")
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("لا توجد بيانات للوكلاء بعد")
            with cr:
                tl = stats.get("token_timeline", [])
                if tl:
                    fig = go.Figure(go.Scatter(
                        x=[d["date"] for d in tl], y=[d["tokens"] for d in tl],
                        mode="lines+markers", fill="tozeroy",
                        line=dict(color="#FFD700"), fillcolor="rgba(255,215,0,0.1)"))
                    fig.update_layout(title="استهلاك التوكنز", plot_bgcolor="rgba(0,0,0,0)",
                                      paper_bgcolor="rgba(0,0,0,0)",
                                      font_color="#cccccc", title_font_color="#FFD700")
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("لا توجد بيانات بعد")

        except requests.exceptions.ConnectionError:
            # Demo mode when backend is offline
            st.warning("⚠️ الـ Backend مش شغال — بيانات تجريبية")
            import plotly.express as px
            import plotly.graph_objects as go
            import random

            cols  = st.columns(4)
            demo  = [("👥 مستخدمون","12"),("📋 خطط","48"),
                     ("📨 طلبات","320"),("⚡ استجابة","850ms")]
            for col, (label, value) in zip(cols, demo):
                with col:
                    st.markdown(f"""
                    <div class='stat-card'>
                        <div class='stat-number'>{value}</div>
                        <div class='stat-label'>{label}</div>
                    </div>""", unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            cl, cr = st.columns(2)
            with cl:
                fig = px.bar(x=["Fitness","Nutrition","Motivation","Supervisor"],
                             y=[45,30,15,10], title="استخدام الوكلاء (تجريبي)",
                             color=[45,30,15,10],
                             color_continuous_scale=[[0,"#1a1a2e"],[1,"#FFD700"]])
                fig.update_layout(plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                                  font_color="#cccccc", title_font_color="#FFD700")
                st.plotly_chart(fig, use_container_width=True)
            with cr:
                days   = [f"يوم {i+1}" for i in range(7)]
                tokens = [random.randint(800,3000) for _ in range(7)]
                fig = go.Figure(go.Scatter(x=days, y=tokens, mode="lines+markers",
                                           fill="tozeroy", line=dict(color="#FFD700"),
                                           fillcolor="rgba(255,215,0,0.1)"))
                fig.update_layout(title="استهلاك التوكنز (تجريبي)",
                                  plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                                  font_color="#cccccc", title_font_color="#FFD700")
                st.plotly_chart(fig, use_container_width=True)

        except Exception as ex:
            st.error(f"❌ خطأ غير متوقع: {ex}")

    # ── Tab 4: 3D Avatar ─────────────────────────────────────────────────────
    with tab4:
        st.markdown("<h1 style='text-align:center;'>🤖 مدربك الشخصي ثلاثي الأبعاد</h1>",
                    unsafe_allow_html=True)
        st.markdown("<p style='text-align:center;color:#888;margin-bottom:1rem;'>"
                    "اختر التمرين وشوف المدرب بيعمله live!</p>", unsafe_allow_html=True)
        st.markdown("<div class='divider-gold'></div>", unsafe_allow_html=True)
        show_avatar(weight_kg=weight_kg, height_cm=height_cm,
                    age=int(age), goal=goal, gender=gender, height_px=520)


if st.session_state.logged_in:
    show_app()
else:
    show_landing()