import streamlit as st

st.set_page_config(
    page_title="Smart Home & AC Advisor",
    page_icon="❄️",
    layout="centered",
)

st.markdown(
    """
    <style>
        .stApp {
            background: linear-gradient(160deg, #071324 0%, #0d1b2a 55%, #050a12 100%);
            color: #f8fafc;
            direction: rtl;
        }
        .hero {
            background: rgba(15, 23, 42, 0.88);
            border: 1px solid rgba(56, 189, 248, 0.35);
            border-radius: 22px;
            padding: 20px;
            text-align: center;
            margin-bottom: 16px;
        }
        .hero-title {
            font-size: 1.7rem;
            font-weight: 900;
            color: #38bdf8;
            margin-bottom: 6px;
        }
        .card {
            background: rgba(15, 23, 42, 0.85);
            border-right: 5px solid #38bdf8;
            border-radius: 18px;
            padding: 18px;
            margin-top: 14px;
        }
        .badge {
            display: inline-block;
            background: rgba(56, 189, 248, 0.16);
            color: #7dd3fc;
            padding: 5px 12px;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.9rem;
            margin-bottom: 10px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <div class="hero-title">🏠❄️ نظام خبير للتحكم في التكييف والمنزل الذكي</div>
        <div style="color:#cbd5e1; font-size:0.95rem;">
            أدخل بيانات الغرفة والهدف المطلوب للحصول على قرار تشغيل التكييف ونصائح توفير الطاقة.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

room_temp = st.slider("درجة حرارة الغرفة (°C)", 15.0, 45.0, 29.0, 0.5)
humidity = st.slider("نسبة الرطوبة (%)", 15, 95, 60, 1)
people = st.slider("عدد الأشخاص في الغرفة", 0, 8, 2, 1)
goal = st.selectbox("الهدف الأساسي الآن:", ["راحة مثالية", "توفير الكهرباء", "نوم هادئ"])

if st.button("⚡ تحليل وإصدار القرار الذكي", use_container_width=True):
    if people == 0:
        decision = "إيقاف التكييف (Off) وتشغيل تهوية خفيفة فقط"
        target_temp = "—"
        saving = "توفير عالٍ (~95%)"
        tip = "الغرفة خالية حالياً؛ إطفاء التكييف يوفر الطاقة ويمنع الهدر."
    elif room_temp <= 23 and goal != "توفير الكهرباء":
        decision = "وضع المروحة / التهوية فقط (Fan / Dry)"
        target_temp = "24°C"
        saving = "توفير مرتفع (~70%)"
        tip = "حرارة الغرفة مناسبة بالفعل؛ استخدم التهوية أو خفّض الرطوبة بدل التبريد الكامل."
    else:
        base_ac = 24.0
        if goal == "نوم هادئ":
            base_ac = 25.0
        elif goal == "توفير الكهرباء":
            base_ac = 26.0
        elif room_temp >= 34:
            base_ac = 22.5

        if humidity >= 70:
            base_ac -= 0.5

        target_temp = f"{base_ac:.1f}°C"
        decision = f"تشغيل التكييف على {target_temp} (وضع {'Eco' if goal == 'توفير الكهرباء' else 'Auto'})"
        saving = "توفير متوسط (~35%)" if goal == "توفير الكهرباء" else "استهلاك معتدل"
        tip = "أغلق الأبواب والنوافذ جيداً، وتجنب ضبط التكييف أقل من 22°C لتقليل الضغط على الكمبروسر."

    st.markdown(
        f"""
        <div class="card">
            <div class="badge">🎯 قرار النظام الخبير</div>
            <div style="font-size:1.15rem; font-weight:800; color:#f8fafc; margin-bottom:8px;">
                {decision}
            </div>
            <div style="color:#cbd5e1; line-height:1.8;">
                • <strong>الحرارة المستهدفة:</strong> {target_temp}<br>
                • <strong>تقدير الطاقة:</strong> {saving}<br>
                • <strong>نصيحة ذكية:</strong> {tip}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
        )
    
