import streamlit as st

st.set_page_config(
    page_title="Temperature Advisor System",
    page_icon="🌡️",
    layout="centered"
)

st.markdown("""
<style>
    .stApp {
        background: radial-gradient(circle at top right, #0f172a 0%, #020617 70%);
        color: #f8fafc;
    }
    .advisor-hero {
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.95), rgba(30, 41, 59, 0.85));
        border: 1px solid rgba(56, 189, 248, 0.35);
        border-radius: 22px;
        padding: 24px;
        box-shadow: 0 12px 30px rgba(0, 0, 0, 0.45);
        margin-bottom: 18px;
        text-align: center;
    }
    .hero-title {
        font-size: 2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #38bdf8, #34d399, #fb923c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 8px;
    }
    .hero-sub {
        color: #cbd5e1;
        font-size: 0.98rem;
        line-height: 1.6;
    }
    .metric-row {
        display: flex;
        gap: 12px;
        margin: 14px 0 18px 0;
    }
    .metric-box {
        flex: 1;
        background: rgba(15, 23, 42, 0.8);
        border: 1px solid rgba(148, 163, 184, 0.25);
        border-radius: 16px;
        padding: 14px;
        text-align: center;
    }
    .metric-label {
        font-size: 0.82rem;
        color: #94a3b8;
        margin-bottom: 4px;
    }
    .metric-val {
        font-size: 1.25rem;
        font-weight: 800;
        color: #38bdf8;
    }
    div.stButton > button {
        width: 100%;
        background: linear-gradient(90deg, #0284c7, #0d9488) !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        font-size: 1.05rem !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 12px 20px !important;
        box-shadow: 0 6px 18px rgba(13, 148, 136, 0.35) !important;
    }
    .advice-cold {
        background: linear-gradient(135deg, rgba(29, 78, 216, 0.28), rgba(14, 165, 233, 0.18));
        border: 1px solid #38bdf8;
        border-left: 6px solid #38bdf8;
        color: #e0f2fe;
        padding: 18px;
        border-radius: 16px;
        margin-top: 14px;
    }
    .advice-nice {
        background: linear-gradient(135deg, rgba(5, 150, 105, 0.28), rgba(16, 185, 129, 0.18));
        border: 1px solid #34d399;
        border-left: 6px solid #10b981;
        color: #d1fae5;
        padding: 18px;
        border-radius: 16px;
        margin-top: 14px;
    }
    .advice-hot {
        background: linear-gradient(135deg, rgba(234, 88, 12, 0.3), rgba(239, 68, 68, 0.2));
        border: 1px solid #fb923c;
        border-left: 6px solid #f97316;
        color: #ffedd5;
        padding: 18px;
        border-radius: 16px;
        margin-top: 14px;
    }
    .advice-heading {
        font-size: 1.15rem;
        font-weight: 800;
        margin-bottom: 6px;
    }
    .advice-tip {
        font-size: 0.96rem;
        color: #f1f5f9;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="advisor-hero">
    <div class="hero-title">🌡️ Temperature Advisor System</div>
    <div class="hero-sub">
        أدخل درجة الحرارة بالدرجة المئوية للحصول على النصيحة المناسبة وحالة الطقس والنشاط المقترح.
    </div>
</div>
""", unsafe_allow_html=True)

temp_c = st.number_input(
    "Enter temperature in °C:",
    min_value=-50.0,
    max_value=60.0,
    value=20.0,
    step=1.0
)

temp_f = (temp_c * 9 / 5) + 32

if temp_c < 18:
    status_label = "❄️ بارد (Cold)"
elif temp_c <= 30:
    status_label = "🌤️ لطيف (Nice)"
else:
    status_label = "🔥 حار جداً (Very Hot)"

st.markdown(f"""
<div class="metric-row">
    <div class="metric-box">
        <div class="metric-label">الدرجة المئوية</div>
        <div class="metric-val">{temp_c:.1f} °C</div>
    </div>
    <div class="metric-box">
        <div class="metric-label">بالفهرنهايت</div>
        <div class="metric-val">{temp_f:.1f} °F</div>
    </div>
    <div class="metric-box">
        <div class="metric-label">الحالة المبدئية</div>
        <div class="metric-val">{status_label}</div>
    </div>
</div>
""", unsafe_allow_html=True)

if st.button("⚡ Get Advice"):
    if temp_c < 18:
        st.markdown("""
        <div class="advice-cold">
            <div class="advice-heading">❄️ Cold Weather: Wear a warm jacket.</div>
            <div class="advice-tip">نصيحة إضافية: اختاري ملابس ثقيلة ومريحة، ويفضّل مشروب دافئ وأنشطة داخلية.</div>
        </div>
        """, unsafe_allow_html=True)
    elif temp_c <= 30:
        st.markdown("""
        <div class="advice-nice">
            <div class="advice-heading">☀️ Nice Weather: Light and comfortable clothes are suitable.</div>
            <div class="advice-tip">نصيحة إضافية: جو ممتاز للمشي أو الخروج في الهواء الطلق.</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="advice-hot">
            <div class="advice-heading">🔥 Very Hot Weather: Stay indoors, avoid direct sun, and drink plenty of water.</div>
            <div class="advice-tip">نصيحة إضافية: تجنبي التعرض المباشر للشمس وقت الذروة وحافظي على ترطيب جسمك باستمرار.</div>
        </div>
        """, unsafe_allow_html=True)
        
