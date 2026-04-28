# ══════════════════════════════════════════════════════════════
#  avatar_component.py  —  حط الملف ده في frontend/
#  الاستخدام: from avatar_component import show_avatar
# ══════════════════════════════════════════════════════════════

import streamlit as st
import streamlit.components.v1 as components
import os, json


def show_avatar(weight_kg: float = 75.0,
                height_cm: float = 175.0,
                age: int = 25,
                goal: str = "weight_loss",
                gender: str = "male",
                height_px: int = 480):
    """
    يعرض الـ 3D Avatar داخل Streamlit.
    استدعيه في أي Tab أو صفحة تريدها.
    """
    # قراءة ملف HTML
    html_path = os.path.join(os.path.dirname(__file__), "avatar_3d.html")
    with open(html_path, "r", encoding="utf-8") as f:
        html_code = f.read()

    # حقن بيانات المستخدم عبر JS مباشرةً في HTML
    config_js = f"""
    <script>
    // بيانات المستخدم من Streamlit
    window._FITAI_CONFIG = {{
        weight: {weight_kg},
        height: {height_cm},
        age:    {age},
        goal:   "{goal}",
        gender: "{gender}"
    }};

    // Override CONFIG عند تحميل الصفحة
    document.addEventListener('DOMContentLoaded', function() {{
        if (typeof CONFIG !== 'undefined') {{
            Object.assign(CONFIG, window._FITAI_CONFIG);
            if (typeof updateInfoPanel === 'function') updateInfoPanel();
            if (typeof rebuildAvatar  === 'function') rebuildAvatar();
        }}
    }});
    </script>
    """

    # حقن الـ config قبل نهاية body
    html_code = html_code.replace("</body>", config_js + "</body>")

    components.html(html_code, height=height_px, scrolling=False)
