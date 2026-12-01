import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="AetherHome | نظام التحكم الذكي في التكييف والطاقة",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- تهيئة حالة الجلسة ---
if "ac_history" not in st.session_state:
    st.session_state.ac_history = []

if "room_temp" not in st.session_state:
    st.session_state.room_temp = 30.0
if "humidity" not in st.session_state:
    st.session_state.humidity = 62
if "people" not in st.session_state:
    st.session_state.people = 2
if "sun_exposure" not in st.session_state:
    st.session_state.sun_exposure = "متوسطة"

if "room2_temp" not in st.session_state:
    st.session_state.room2_temp = 26.5
if "room2_humidity" not in st.session_state:
    st.session_state.room2_humidity = 55
if "room2_people" not in st.session_state:
    st.session_state.room2_people = 1
if "room2_sun" not in st.session_state:
    st.session_state.room2_sun = "منخفضة"


# --- محرك القرار الخبير ومحاكاة الطاقة ---
def evaluate_smart_ac(
    room_name: str,
    room_temp: float,
    humidity: float,
    people: int,
    sun_exposure: str,
    goal: str,
    tariff_per_kwh: float,
    ac_power_kw: float,
):
    rules_triggered = []
    sun_bonus = {"منخفضة": 0.0, "متوسطة": 1.2, "مباشرة وقوية": 2.8}.get(sun_exposure, 1.0)
    people_bonus = people * 0.45
    humidity_bonus = max(0.0, (humidity - 50) * 0.05)
    effective_temp = round(room_temp + sun_bonus + people_bonus + humidity_bonus, 1)

    if people == 0:
        rules_triggered.append("القاعدة 1: عدم وجود أشخاص في الغرفة (Occupancy = 0) -> أولوية قصوى لتوفير الطاقة.")
        if sun_exposure == "مباشرة وقوية" and room_temp >= 33:
            mode = "Dry / Pre-Cool خفيف (15 دقيقة)"
            target_c = 26.0
            duty_cycle = 0.25
            theme = {"top": "#271908", "bottom": "#080502", "accent": "#fbbf24", "badge": "☀️ إشغال صفر + حرارة عالية"}
            tip = "الغرفة فارغة لكن الحرارة مرتفعة جداً؛ تبريد خفيف مؤقت يمنع ارتفاع حرارة الأثاث والجدران."
        else:
            mode = "إيقاف التكييف (OFF) + تهوية طبيعية"
            target_c = None
            duty_cycle = 0.05
            theme = {"top": "#07261f", "bottom": "#020c0a", "accent": "#34d399", "badge": "🌿 وضع توفير مثالي (غرفة خالية)"}
            tip = "لا يوجد أحد داخل الغرفة؛ إيقاف التكييف يوفر معظم الاستهلاك دون أي تأثير على الراحة."
    elif effective_temp <= 23.5 and goal != "تبريد سريع":
        rules_triggered.append(f"القاعدة 2: الحرارة الفعلية المحسوبة ({effective_temp}°C) معتدلة بالفعل.")
        if humidity >= 72:
            mode = "وضع إزالة الرطوبة / المروحة (Dry / Fan)"
            target_c = 24.5
            duty_cycle = 0.35
            theme = {"top": "#092136", "bottom": "#030a12", "accent": "#38bdf8", "badge": "💧 رطوبة عالية وحرارة معتدلة"}
            tip = "الحرارة مقبولة لكن الرطوبة مرتفعة؛ وضع Dry يقلل الإحساس باللزوجة باستهلاك أقل من التبريد الكامل."
        else:
            mode = "المروحة فقط (Fan Mode)"
            target_c = None
            duty_cycle = 0.15
            theme = {"top": "#082924", "bottom": "#030c0a", "accent": "#2dd4bf", "badge": "🍃 راحة طبيعية بدون تبريد ثقيل"}
            tip = "الغرفة مريحة بطبيعتها؛ تشغيل المروحة يحرك الهواء بتكلفة شبه معدومة."
    else:
        rules_triggered.append(f"القاعدة 3: الحرارة الفعلية ({effective_temp}°C) تتطلب تبريداً نشطاً لـ ({room_name}).")
        base_target = 24.0
        if goal == "توفير الكهرباء":
            base_target = 26.0
            duty_cycle = 0.55
            mode = "وضع Eco الاقتصادي"
            rules_triggered.append("القاعدة 4A: هدف (توفير الكهرباء) يرفع الحرارة المستهدفة إلى 26.0°C لتقليل دورات الكمبروسر.")
        elif goal == "نوم هادئ":
            base_target = 25.0
            duty_cycle = 0.50
            mode = "وضع النوم الهادئ (Sleep / Quiet)"
            rules_triggered.append("القاعدة 4B: هدف (نوم هادئ) يضبط الحرارة عند 25.0°C لتجنب البرودة الزائدة أثناء النوم.")
        elif goal == "تبريد سريع":
            base_target = 22.0 if effective_temp >= 34 else 23.0
            duty_cycle = 0.85
            mode = "وضع التبريد السريع (Turbo / Cool)"
            rules_triggered.append("القاعدة 4C: هدف (تبريد سريع) يخفض الحرارة المستهدفة لتسريع الوصول للراحة.")
        else:
            base_target = 24.0
            duty_cycle = 0.65
            mode = "وضع التلقائي المتوازن (Auto Comfort)"
            rules_triggered.append("القاعدة 4D: هدف (راحة مثالية) يوازن بين 24.0°C واستقرار الاستهلاك.")

        if humidity >= 75:
            base_target = round(base_target - 0.5, 1)
            rules_triggered.append("القاعدة 5: رطوبة مرتفعة (≥75%) -> خفض طفيف بمقدار 0.5°C لرفع الشعور بالانتعاش.")

        if room_name == "غرفة أطفال":
            base_target = max(24.0, base_target)
            rules_triggered.append("القاعدة 6: غرفة أطفال -> الحفاظ على حد أدنى مريح لا يقل عن 24.0°C.")

        target_c = base_target
        if effective_temp >= 36:
            theme = {"top": "#360d0c", "bottom": "#0d0304", "accent": "#f87171", "badge": "🔥 حمل حراري مرتفع جداً"}
        elif effective_temp >= 30:
            theme = {"top": "#2e1907", "bottom": "#0b0602", "accent": "#fb923c", "badge": "☀️ تبريد نشط مطلوب"}
        else:
            theme = {"top": "#0b2239", "bottom": "#040a14", "accent": "#38bdf8", "badge": "❄️ تبريد متوازن"}

        tip = "أغلق النوافذ والأبواب بإحكام، ونظّف الفلاتر دورياً لأن الفلاتر المتسخة قد ترفع استهلاك التكييف 10%–15%."

    if sun_exposure == "مباشرة وقوية":
        tip += " يُنصح بإسدال الستائر العازلة للشمس لتقليل الحمل الحراري المباشر."

    est_kw = round(ac_power_kw * duty_cycle, 2)
    full_load_kw = round(ac_power_kw * 0.9, 2)
    saved_kw = max(0.0, round(full_load_kw - est_kw, 2))

    cost_hr = round(est_kw * tariff_per_kwh, 2)
    cost_day_8h = round(cost_hr * 8, 2)
    cost_month_est = round(cost_day_8h * 30, 2)
    saved_month_est = round(saved_kw * tariff_per_kwh * 8 * 30, 2)

    efficiency_score = int(max(15, min(98, round((1 - duty_cycle * 0.75) * 100))))

    return {
        "effective_temp": effective_temp,
        "mode": mode,
        "target_c": target_c,
        "duty_pct": int(round(duty_cycle * 100)),
        "est_kw": est_kw,
        "saved_kw": saved_kw,
        "cost_hr": cost_hr,
        "cost_day_8h": cost_day_8h,
        "cost_month_est": cost_month_est,
        "saved_month_est": saved_month_est,
        "efficiency_score": efficiency_score,
        "theme": theme,
        "tip": tip,
        "rules": rules_triggered,
    }


# --- الشريط الجانبي ---
with st.sidebar:
    st.markdown("## ⚙️ إعدادات المنزل والطاقة")
    room_options = ["غرفة المعيشة", "غرفة النوم", "المكتب", "غرفة أطفال"]
    room_name = st.selectbox("الغرفة الأساسية:", room_options)
    goal = st.selectbox(
        "الهدف الأساسي:",
        ["راحة مثالية", "توفير الكهرباء", "نوم هادئ", "تبريد سريع"],
    )

    st.divider()
    st.markdown("### ⚡ بيانات التكييف والتعريفة")
    ac_power_kw = st.slider("قدرة التكييف الاسمية (kW)", 1.0, 5.0, 2.2, 0.1)
    tariff_per_kwh = st.number_input("سعر الكيلووات/ساعة", min_value=0.1, max_value=50.0, value=2.5, step=0.1)

    st.divider()
    preset = st.selectbox(
        "سيناريوهات جاهزة سريعة:",
        [
            "تخصيص يدوي",
            "🔥 ذروة الظهيرة وشمس قوية",
            "🌙 وقت النوم ورطوبة متوسطة",
            "🚪 غرفة فارغة أثناء الخروج",
            "🍃 جو معتدل صباحي",
        ],
    )
    if preset == "🔥 ذروة الظهيرة وشمس قوية":
        st.session_state.room_temp = 35.0
        st.session_state.humidity = 58
        st.session_state.people = 3
        st.session_state.sun_exposure = "مباشرة وقوية"
    elif preset == "🌙 وقت النوم ورطوبة متوسطة":
        st.session_state.room_temp = 27.5
        st.session_state.humidity = 65
        st.session_state.people = 2
        st.session_state.sun_exposure = "منخفضة"
    elif preset == "🚪 غرفة فارغة أثناء الخروج":
        st.session_state.room_temp = 31.0
        st.session_state.humidity = 55
        st.session_state.people = 0
        st.session_state.sun_exposure = "متوسطة"
    elif preset == "🍃 جو معتدل صباحي":
        st.session_state.room_temp = 23.0
        st.session_state.humidity = 50
        st.session_state.people = 1
        st.session_state.sun_exposure = "منخفضة"

    st.divider()
    if st.button("🗑️ مسح سجل القرارات", use_container_width=True):
        st.session_state.ac_history = []
        st.rerun()

# --- مدخلات الغرفة الأساسية ---
c1, c2, c3, c4 = st.columns(4)
with c1:
    room_temp = st.slider("حرارة الغرفة الأساسية (°C)", 15.0, 46.0, float(st.session_state.room_temp), 0.5)
with c2:
    humidity = st.slider("الرطوبة (%)", 15, 95, int(st.session_state.humidity), 1)
with c3:
    people = st.slider("عدد الأشخاص", 0, 8, int(st.session_state.people), 1)
with c4:
    sun_exposure = st.selectbox(
        "التعرض للشمس",
        ["منخفضة", "متوسطة", "مباشرة وقوية"],
        index=["منخفضة", "متوسطة", "مباشرة وقوية"].index(st.session_state.sun_exposure),
    )

st.session_state.room_temp = room_temp
st.session_state.humidity = humidity
st.session_state.people = people
st.session_state.sun_exposure = sun_exposure

res = evaluate_smart_ac(
    room_name=room_name,
    room_temp=room_temp,
    humidity=humidity,
    people=people,
    sun_exposure=sun_exposure,
    goal=goal,
    tariff_per_kwh=tariff_per_kwh,
    ac_power_kw=ac_power_kw,
)
th = res["theme"]

# --- ثيم وتنسيقات ---
st.markdown(
    f"""
    <style>
        .stApp {{
            background: radial-gradient(circle at top right, {th["top"]} 0%, {th["bottom"]} 78%);
            color: #f8fafc;
            direction: rtl;
        }}
        .hero-panel {{
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.9), rgba(30, 41, 59, 0.72));
            border: 1px solid {th["accent"]}55;
            border-radius: 24px;
            padding: 24px 28px;
            box-shadow: 0 18px 42px rgba(0, 0, 0, 0.45);
            margin-bottom: 18px;
        }}
        .hero-title {{
            font-size: 2.05rem;
            font-weight: 900;
            color: {th["accent"]};
            margin-bottom: 6px;
        }}
        .pill {{
            display: inline-block;
            background: {th["accent"]}22;
            border: 1px solid {th["accent"]}88;
            color: #f8fafc;
            padding: 6px 14px;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.9rem;
            margin-top: 8px;
        }}
        .panel-card {{
            background: rgba(15, 23, 42, 0.82);
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-top: 4px solid {th["accent"]};
            border-radius: 20px;
            padding: 20px;
            margin-bottom: 14px;
        }}
        .panel-title {{
            font-size: 1.15rem;
            font-weight: 800;
            color: {th["accent"]};
            margin-bottom: 10px;
        }}
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 12px;
            margin: 14px 0 18px 0;
        }}
        @media (max-width: 768px) {{
            .kpi-grid {{
                grid-template-columns: repeat(2, 1fr);
            }}
        }}
        .kpi-box {{
            background: rgba(15, 23, 42, 0.88);
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-radius: 18px;
            padding: 16px;
            text-align: center;
        }}
        .kpi-label {{
            color: #94a3b8;
            font-size: 0.85rem;
            margin-bottom: 6px;
        }}
        .kpi-num {{
            font-size: 1.45rem;
            font-weight: 900;
            color: #f8fafc;
        }}
        .kpi-note {{
            color: {th["accent"]};
            font-size: 0.82rem;
            margin-top: 4px;
            font-weight: 600;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- الترويسة ---
target_display = f"{res['target_c']} °C" if res["target_c"] is not None else "غير مطلوب (تهوية/إيقاف)"
st.markdown(
    f"""
    <div class="hero-panel">
        <div class="hero-title">🏠❄️ AetherHome — مركز التحكم الذكي في التكييف والطاقة</div>
        <div style="color: #cbd5e1; font-size: 1rem;">
            الغرفة النشطة: <strong>{room_name}</strong> &nbsp;|&nbsp; القرار الفوري: <strong>{res["mode"]}</strong>
        </div>
        <div class="pill">{th["badge"]} &nbsp;|&nbsp; الحرارة المستهدفة: {target_display} &nbsp;|&nbsp; كفاءة الطاقة: {res["efficiency_score"]}%</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- مؤشرات الأداء الرئيسية ---
st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-box">
            <div class="kpi-label">الحرارة الفعلية للغرفة</div>
            <div class="kpi-num">{res["effective_temp"]} °C</div>
            <div class="kpi-note">مقاسة: {room_temp}°C + شمس/إشغال</div>
        </div>
        <div class="kpi-box">
            <div class="kpi-label">نسبة تشغيل الضاغط</div>
            <div class="kpi-num">{res["duty_pct"]}%</div>
            <div class="kpi-note">استهلاك تقديري: {res["est_kw"]} kW</div>
        </div>
        <div class="kpi-box">
            <div class="kpi-label">التكلفة التقديرية (8 ساعات)</div>
            <div class="kpi-num">{res["cost_day_8h"]}</div>
            <div class="kpi-note">{res["cost_hr"]} / ساعة</div>
        </div>
        <div class="kpi-box">
            <div class="kpi-label">توفير شهري متوقع</div>
            <div class="kpi-num">{res["saved_month_est"]}</div>
            <div class="kpi-note">مقارنة بالتشغيل الأقصى المستمر</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.progress(res["efficiency_score"] / 100, text=f"مؤشر كفاءة وترشيد الطاقة للقرار الحالي: {res['efficiency_score']}%")

# حفظ القرار في السجل
s_col1, s_col2 = st.columns([2.5, 1])
with s_col1:
    note_txt = st.text_input("ملاحظة للقرار (اختياري):", placeholder="مثال: تشغيل قبل العودة للمنزل، غرفة النوم ليلاً...")
with s_col2:
    st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    if st.button("💾 حفظ القرار في السجل", use_container_width=True):
        st.session_state.ac_history.insert(
            0,
            {
                "الوقت": datetime.now().strftime("%I:%M %p"),
                "الغرفة": room_name,
                "حرارة الغرفة (°C)": room_temp,
                "الحرارة الفعلية (°C)": res["effective_temp"],
                "القرار / الوضع": res["mode"],
                "المستهدف (°C)": res["target_c"] if res["target_c"] is not None else "-",
                "تكلفة 8س": res["cost_day_8h"],
                "ملاحظة": note_txt.strip() or goal,
            },
        )
        st.success("تم حفظ القرار في السجل!")

st.markdown("---")

# --- التبويبات الرئيسية ---
t1, t2, t3, t4, t5 = st.tabs(
    [
        "🧠 القرار وشرح النظام الخبير",
        "⚖️ مقارنة غرفتين في نفس الوقت",
        "🕒 محاكاة فترات اليوم",
        "⚡ تحليل الطاقة والتوفير",
        "🗂️ سجل القرارات",
    ]
)

with t1:
    c_left, c_right = st.columns([1.2, 1])
    with c_left:
        st.markdown(
            f"""
            <div class="panel-card">
                <div class="panel-title">🎯 التوصية التنفيذية</div>
                <p style="font-size:1.12rem; font-weight:800; color:#f8fafc; margin-bottom:10px;">
                    {res["mode"]} — {target_display}
                </p>
                <p style="color:#e2e8f0; line-height:1.8;">
                    {res["tip"]}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with c_right:
        rules_li = "".join([f"<li style='margin-bottom:8px;'>{r}</li>" for r in res["rules"]])
        st.markdown(
            f"""
            <div class="panel-card">
                <div class="panel-title">🔍 لماذا اتخذ النظام هذا القرار؟ (Rule Trace)</div>
                <ul style="padding-right:18px; color:#cbd5e1; line-height:1.7;">
                    {rules_li}
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

with t2:
    st.markdown("### ⚖️ مقارنة مباشرة بين غرفتين في نفس الوقت")
    other_rooms = [r for r in room_options if r != room_name]
    room2_name = st.selectbox("اختر الغرفة الثانية للمقارنة:", other_rooms)

    r2_c1, r2_c2, r2_c3, r2_c4 = st.columns(4)
    with r2_c1:
        r2_temp = st.slider("حرارة الغرفة الثانية (°C)", 15.0, 46.0, float(st.session_state.room2_temp), 0.5)
    with r2_c2:
        r2_hum = st.slider("رطوبة الغرفة الثانية (%)", 15, 95, int(st.session_state.room2_humidity), 1)
    with r2_c3:
        r2_ppl = st.slider("أشخاص الغرفة الثانية", 0, 8, int(st.session_state.room2_people), 1)
    with r2_c4:
        r2_sun = st.selectbox(
            "شمس الغرفة الثانية",
            ["منخفضة", "متوسطة", "مباشرة وقوية"],
            index=["منخفضة", "متوسطة", "مباشرة وقوية"].index(st.session_state.room2_sun),
        )

    st.session_state.room2_temp = r2_temp
    st.session_state.room2_humidity = r2_hum
    st.session_state.room2_people = r2_ppl
    st.session_state.room2_sun = r2_sun

    res2 = evaluate_smart_ac(
        room_name=room2_name,
        room_temp=r2_temp,
        humidity=r2_hum,
        people=r2_ppl,
        sun_exposure=r2_sun,
        goal=goal,
        tariff_per_kwh=tariff_per_kwh,
        ac_power_kw=ac_power_kw,
    )

    comp_col1, comp_col2 = st.columns(2)
    with comp_col1:
        st.markdown(
            f"""
            <div class="panel-card">
                <div class="panel-title">🏠 الغرفة الأولى: {room_name}</div>
                <p style="color:#f8fafc; font-weight:800;">القرار: {res["mode"]}</p>
                <p style="color:#cbd5e1; line-height:1.8;">
                    • <strong>الحرارة الفعلية:</strong> {res["effective_temp"]} °C (مقاسة {room_temp}°C)<br>
                    • <strong>الحرارة المستهدفة:</strong> {res["target_c"] if res["target_c"] is not None else "-"}<br>
                    • <strong>كفاءة الطاقة:</strong> {res["efficiency_score"]}% (الضاغط {res["duty_pct"]}%)<br>
                    • <strong>تكلفة 8 ساعات / توفير شهري:</strong> {res["cost_day_8h"]} / {res["saved_month_est"]}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with comp_col2:
        st.markdown(
            f"""
            <div class="panel-card">
                <div class="panel-title">🏡 الغرفة الثانية: {room2_name}</div>
                <p style="color:#f8fafc; font-weight:800;">القرار: {res2["mode"]}</p>
                <p style="color:#cbd5e1; line-height:1.8;">
                    • <strong>الحرارة الفعلية:</strong> {res2["effective_temp"]} °C (مقاسة {r2_temp}°C)<br>
                    • <strong>الحرارة المستهدفة:</strong> {res2["target_c"] if res2["target_c"] is not None else "-"}<br>
                    • <strong>كفاءة الطاقة:</strong> {res2["efficiency_score"]}% (الضاغط {res2["duty_pct"]}%)<br>
                    • <strong>تكلفة 8 ساعات / توفير شهري:</strong> {res2["cost_day_8h"]} / {res2["saved_month_est"]}
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    total_cost_8h = round(res["cost_day_8h"] + res2["cost_day_8h"], 2)
    total_saved_mo = round(res["saved_month_est"] + res2["saved_month_est"], 2)
    st.info(f"**إجمالي الغرفتين معاً:** تكلفة 8 ساعات تقديرية = **{total_cost_8h}** | إجمالي التوفير الشهري المتوقع = **{total_saved_mo}**")

    df_rooms_comp = pd.DataFrame(
        {
            "الحرارة الفعلية (°C)": [res["effective_temp"], res2["effective_temp"]],
            "كفاءة الطاقة (%)": [res["efficiency_score"], res2["efficiency_score"]],
            "تكلفة 8 ساعات": [res["cost_day_8h"], res2["cost_day_8h"]],
        },
        index=[room_name, room2_name],
    )
    st.bar_chart(df_rooms_comp, height=260)

with t3:
    st.markdown("### 🕒 محاكاة سلوك التكييف والغرفة خلال فترات اليوم")
    periods = [
        ("الصباح الباكر (07:00)", max(17.
