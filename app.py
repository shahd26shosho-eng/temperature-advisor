import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="AetherHome | التحكم الذكي في التكييف",
    page_icon="🏠",
    layout="wide",
)

if "ac_history" not in st.session_state:
    st.session_state.ac_history = []


def evaluate_ac(room_name, room_temp, humidity, people, sun_exposure, goal, tariff, power_kw):
    rules = []
    sun_add = 0.0
    if sun_exposure == "متوسطة":
        sun_add = 1.2
    elif sun_exposure == "مباشرة وقوية":
        sun_add = 2.8

    people_add = people * 0.45
    hum_add = max(0.0, (humidity - 50) * 0.05)
    eff_temp = round(room_temp + sun_add + people_add + hum_add, 1)

    if people == 0:
        rules.append("لا يوجد أشخاص في الغرفة -> أولوية توفير الطاقة.")
        if sun_exposure == "مباشرة وقوية" and room_temp >= 33:
            mode = "تبريد خفيف مؤقت (15 دقيقة)"
            target = 26.0
            duty = 0.25
            accent = "#fbbf24"
            badge = "☀️ غرفة خالية + حرارة مرتفعة"
            tip = "الغرفة فارغة لكن الحرارة عالية؛ تشغيل خفيف مؤقت يمنع سخونة الغرفة الزائدة."
        else:
            mode = "إيقاف التكييف (OFF)"
            target = None
            duty = 0.05
            accent = "#34d399"
            badge = "🌿 توفير مثالي (غرفة خالية)"
            tip = "إيقاف التكييف يوفر الطاقة بالكامل طالما الغرفة خالية."
    elif eff_temp <= 23.5 and goal != "تبريد سريع":
        rules.append(f"الحرارة الفعلية ({eff_temp}°C) معتدلة بالفعل.")
        if humidity >= 72:
            mode = "وضع إزالة الرطوبة / المروحة"
            target = 24.5
            duty = 0.35
            accent = "#38bdf8"
            badge = "💧 رطوبة مرتفعة وحرارة معتدلة"
            tip = "استخدم وضع إزالة الرطوبة أو المروحة لتقليل الإحساس باللزوجة بتكلفة أقل."
        else:
            mode = "المروحة فقط (Fan)"
            target = None
            duty = 0.15
            accent = "#2dd4bf"
            badge = "🍃 جو مريح طبيعياً"
            tip = "الغرفة مريحة ولا تحتاج تبريداً قوياً الآن."
    else:
        rules.append(f"الحرارة الفعلية ({eff_temp}°C) تتطلب تبريداً.")
        if goal == "توفير الكهرباء":
            target = 26.0
            duty = 0.55
            mode = "وضع Eco الاقتصادي"
            rules.append("هدف توفير الكهرباء -> ضبط الحرارة عند 26.0°C.")
        elif goal == "نوم هادئ":
            target = 25.0
            duty = 0.50
            mode = "وضع النوم الهادئ"
            rules.append("هدف نوم هادئ -> ضبط الحرارة عند 25.0°C.")
        elif goal == "تبريد سريع":
            target = 22.0 if eff_temp >= 34 else 23.0
            duty = 0.85
            mode = "وضع التبريد السريع"
            rules.append("هدف تبريد سريع -> خفض الحرارة المستهدفة.")
        else:
            target = 24.0
            duty = 0.65
            mode = "وضع الراحة التلقائي"
            rules.append("هدف راحة مثالية -> ضبط الحرارة عند 24.0°C.")

        if humidity >= 75:
            target = round(target - 0.5, 1)
            rules.append("رطوبة ≥ 75% -> خفض إضافي 0.5°C.")

        if room_name == "غرفة أطفال":
            target = max(24.0, target)
            rules.append("غرفة أطفال -> حد أدنى 24.0°C.")

        accent = "#f87171" if eff_temp >= 36 else ("#fb923c" if eff_temp >= 30 else "#38bdf8")
        badge = "🔥 حمل حراري مرتفع" if eff_temp >= 36 else "❄️ تبريد نشط"
        tip = "أغلق الأبواب والنوافذ جيداً ونظّف الفلاتر باستمرار لتحسين الكفاءة."

    if sun_exposure == "مباشرة وقوية":
        tip += " يُنصح بإغلاق الستائر لتقليل حرارة الشمس."

    est_kw = round(power_kw * duty, 2)
    max_kw = round(power_kw * 0.9, 2)
    saved_kw = max(0.0, round(max_kw - est_kw, 2))
    cost_hr = round(est_kw * tariff, 2)
    cost_8h = round(cost_hr * 8, 2)
    saved_month = round(saved_kw * tariff * 8 * 30, 2)
    eff_score = int(max(15, min(98, round((1 - duty * 0.75) * 100))))

    return {
        "eff_temp": eff_temp,
        "mode": mode,
        "target": target,
        "duty_pct": int(round(duty * 100)),
        "est_kw": est_kw,
        "cost_hr": cost_hr,
        "cost_8h": cost_8h,
        "saved_month": saved_month,
        "eff_score": eff_score,
        "accent": accent,
        "badge": badge,
        "tip": tip,
        "rules": rules,
    }


with st.sidebar:
    st.header("⚙️ الإعدادات")
    room_options = ["غرفة المعيشة", "غرفة النوم", "المكتب", "غرفة أطفال"]
    room_name = st.selectbox("الغرفة الأساسية", room_options)
    goal = st.selectbox("الهدف", ["راحة مثالية", "توفير الكهرباء", "نوم هادئ", "تبريد سريع"])
    power_kw = st.slider("قدرة التكييف (kW)", 1.0, 5.0, 2.2, 0.1)
    tariff = st.number_input("سعر الكيلووات", 0.1, 50.0, 2.5, 0.1)
    if st.button("🗑️ مسح السجل", use_container_width=True):
        st.session_state.ac_history = []
        st.rerun()

c1, c2, c3, c4 = st.columns(4)
with c1:
    room_temp = st.slider("حرارة الغرفة (°C)", 15.0, 46.0, 30.0, 0.5)
with c2:
    humidity = st.slider("الرطوبة (%)", 15, 95, 62, 1)
with c3:
    people = st.slider("عدد الأشخاص", 0, 8, 2, 1)
with c4:
    sun_exposure = st.selectbox("التعرض للشمس", ["منخفضة", "متوسطة", "مباشرة وقوية"], index=1)

res = evaluate_ac(room_name, room_temp, humidity, people, sun_exposure, goal, tariff, power_kw)

st.markdown(
    f"""
    <style>
        .stApp {{ direction: rtl; }}
        .box {{
            background: rgba(15, 23, 42, 0.85);
            border: 1px solid {res["accent"]}66;
            border-right: 5px solid {res["accent"]};
            border-radius: 16px;
            padding: 18px;
            margin: 12px 0;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🏠❄️ AetherHome — نظام التكييف والمنزل الذكي")
target_str = f"{res['target']} °C" if res["target"] is not None else "غير مطلوب"

st.markdown(
    f"""
    <div class="box">
        <div style="font-weight:800; color:{res['accent']}; margin-bottom:6px;">{res['badge']}</div>
        <div style="font-size:1.2rem; font-weight:800;">القرار: {res['mode']} — المستهدف: {target_str}</div>
        <div style="margin-top:8px; color:#e2e8f0;">{res['tip']}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

m1, m2, m3, m4 = st.columns(4)
m1.metric("الحرارة الفعلية", f"{res['eff_temp']} °C")
m2.metric("تشغيل الضاغط", f"{res['duty_pct']}%")
m3.metric("تكلفة 8 ساعات", f"{res['cost_8h']}")
m4.metric("توفير شهري متوقع", f"{res['saved_month']}")

st.progress(res["eff_score"] / 100, text=f"كفاءة الطاقة: {res['eff_score']}%")

note = st.text_input("ملاحظة للحفظ في السجل (اختياري)")
if st.button("💾 حفظ القرار", use_container_width=True):
    st.session_state.ac_history.insert(
        0,
        {
            "الوقت": datetime.now().strftime("%I:%M %p"),
            "الغرفة": room_name,
            "الحرارة": room_temp,
            "الفعلية": res["eff_temp"],
            "القرار": res["mode"],
            "تكلفة 8س": res["cost_8h"],
            "ملاحظة": note.strip() or goal,
        },
    )
    st.success("تم الحفظ في السجل!")

tab1, tab2, tab3, tab4 = st.tabs(["🧠 شرح القواعد", "⚖️ مقارنة غرفتين", "🕒 فترات اليوم", "🗂️ السجل"])

with tab1:
    for r in res["rules"]:
        st.write(f"• {r}")

with tab2:
    other = [r for r in room_options if r != room_name]
    room2 = st.selectbox("الغرفة الثانية", other)
    r2_c1, r2_c2, r2_c3, r2_c4 = st.columns(4)
    with r2_c1:
        t2 = st.slider("حرارة الغرفة 2 (°C)", 15.0, 46.0, 26.5, 0.5)
    with r2_c2:
        h2 = st.slider("رطوبة الغرفة 2 (%)", 15, 95, 55, 1)
    with r2_c3:
        p2 = st.slider("أشخاص الغرفة 2", 0, 8, 1, 1)
    with r2_c4:
        s2 = st.selectbox("شمس الغرفة 2", ["منخفضة", "متوسطة", "مباشرة وقوية"], index=0)

    res2 = evaluate_ac(room2, t2, h2, p2, s2, goal, tariff, power_kw)
    col_a, col_b = st.columns(2)
    col_a.info(f"**{room_name}:** {res['mode']} | فعلية: {res['eff_temp']}°C | تكلفة 8س: {res['cost_8h']}")
    col_b.info(f"**{room2}:** {res2['mode']} | فعلية: {res2['eff_temp']}°C | تكلفة 8س: {res2['cost_8h']}")

with tab3:
    day_items = [
        ("الصباح الباكر (07:00)", max(17.0, room_temp - 4.0), max(25, humidity - 5), max(0, people - 1), "منخفضة"),
        ("الظهيرة (13:00)", min(46.0, room_temp + 3.0), max(20, humidity - 8), people, "مباشرة وقوية"),
        ("العصر (17:00)", min(45.0, room_temp + 1.0), humidity, min(8, people + 1), "متوسطة"),
        ("المساء (21:00)", max(18.0, room_temp - 1.5), min(95, humidity + 5), people, "منخفضة"),
        ("منتصف الليل (01:00)", max(17.0, room_temp - 3.5), min(95, humidity + 8), min(2, people), "منخفضة"),
    ]
    rows = []
    for label, pt, ph, pp, ps in day_items:
        pr = evaluate_ac(room_name, pt, ph, pp, ps, goal, tariff, power_kw)
        rows.append(
            {
                "الفترة": label,
                "حرارة الغرفة": round(pt, 1),
                "الحرارة الفعلية": pr["eff_temp"],
                "القرار": pr["mode"],
                "الضاغط (%)": pr["duty_pct"],
            }
        )
    df_day = pd.DataFrame(rows)
    st.dataframe(df_day, use_container_width=True, hide_index=True)

with tab4:
    if st.session_state.ac_history:
        df_h = pd.DataFrame(st.session_state.ac_history)
        st.dataframe(df_h, use_container_width=True, hide_index=True)
        st.download_button(
            "📥 تحميل CSV",
            df_h.to_csv(index=False).encode("utf-8-sig"),
            "ac_history.csv",
            "text/csv",
        )
    else:
        st.info("لا توجد قرارات محفوظة بعد.")
        
