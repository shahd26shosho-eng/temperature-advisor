import streamlit as st
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="AetherPulse | مستشار الحرارة والراحة الذكي",
    page_icon="🌡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- تهيئة حالة الجلسة (Session State) ---
if "history" not in st.session_state:
    st.session_state.history = [
        {
            "الوقت": "08:30 ص",
            "المكان / السيناريو": "السويس - الصباح",
            "الحرارة (°C)": 19.0,
            "الإحساس (°C)": 18.5,
            "الرطوبة (%)": 52,
            "النشاط": "مشي خفيف",
            "التقييم": "مريح جداً",
        },
        {
            "الوقت": "02:15 م",
            "المكان / السيناريو": "الذروة الظهيرة",
            "الحرارة (°C)": 35.0,
            "الإحساس (°C)": 38.2,
            "الرطوبة (%)": 45,
            "النشاط": "تنقل سريع",
            "التقييم": "حار / يحتاج ترطيب",
        },
    ]

if "temp_c" not in st.session_state:
    st.session_state.temp_c = 24.0
if "humidity" not in st.session_state:
    st.session_state.humidity = 50
if "wind_kmh" not in st.session_state:
    st.session_state.wind_kmh = 12


# --- دوال الحساب الذكي للطقس والراحة ---
def compute_feels_like(temp_c: float, humidity: float, wind_kmh: float) -> float:
    """حساب الإحساس الحراري التقريبي بناءً على الحرارة والرطوبة والرياح."""
    # مؤشر حرارة مبسط للأجواء الدافئة/الحارة
    if temp_c >= 27.0 and humidity >= 40:
        hi = (
            -8.78469476
            + 1.61139411 * temp_c
            + 2.338548839 * humidity
            - 0.14611605 * temp_c * humidity
            - 0.012308094 * (temp_c ** 2)
            - 0.016424828 * (humidity ** 2)
            + 0.002211732 * (temp_c ** 2) * humidity
            + 0.00072546 * temp_c * (humidity ** 2)
            - 0.000003582 * (temp_c ** 2) * (humidity ** 2)
        )
        return round(hi, 1)
    # تأثير تبريد الرياح للأجواء الباردة
    if temp_c <= 10.0 and wind_kmh > 4.8:
        wc = (
            13.12
            + 0.6215 * temp_c
            - 11.37 * (wind_kmh ** 0.16)
            + 0.3965 * temp_c * (wind_kmh ** 0.16)
        )
        return round(wc, 1)
    # تعديل خفيف للرطوبة والرياح في النطاق المتوسط
    adj = ((humidity - 50) * 0.03) - (max(0.0, wind_kmh - 10) * 0.04)
    return round(temp_c + adj, 1)


def get_climate_profile(feels_c: float, humidity: float, wind_kmh: float, activity: str):
    """إرجاع ملف متكامل للثيم، الراحة، الملابس، الأنشطة، والترطيب."""
    if feels_c < 10:
        theme = {
            "bg_top": "#09192f",
            "bg_bottom": "#030712",
            "accent": "#38bdf8",
            "accent_2": "#818cf8",
            "badge": "❄️ برد قارس / شتوي عميق",
            "comfort_score": max(15, int(45 + feels_c)),
        }
        outfit = [
            "معطف ثقيل عازل للريح أو بليزر شتوي مبطن",
            "طبقة داخلية حرارية (Thermal Base) + كنزة صوف",
            "بنطال طويل ثقيل + جوارب دافئة وأحذية مغلقة",
            "وشاح وقبعة في حال وجود رياح نشطة",
        ]
        activities = [
            "مناسب للأنشطة الداخلية، القراءة، أو المقاهي الدافئة",
            "إذا خرجت للمشي فاختر وقت الظهيرة وتجنب الوقوف طويلاً في الهواء الطلق",
        ]
        hydration_liters = 1.8
    elif feels_c < 18:
        theme = {
            "bg_top": "#0b2239",
            "bg_bottom": "#040914",
            "accent": "#22d3ee",
            "accent_2": "#34d399",
            "badge": "🧥 مائل للبرودة / منعش",
            "comfort_score": min(82, max(55, int(50 + (feels_c - 10) * 3.5))),
        }
        outfit = [
            "جاكيت خفيف أو متوسط أو هودي مريح",
            "تيشيرت قطني أو قميص بأكمام طويلة",
            "بنطال مريح (جينز أو تشينو) وحذاء عملي",
        ]
        activities = [
            "ممتاز للمشي السريع، الجري الخفيف، والتصوير الخارجي",
            "مناسب لجلسات الهواء الطلق مع مشروب دافئ خفيف",
        ]
        hydration_liters = 2.0
    elif feels_c <= 27:
        theme = {
            "bg_top": "#072923",
            "bg_bottom": "#030d0c",
            "accent": "#34d399",
            "accent_2": "#2dd4bf",
            "badge": "🌿 مثالي ومريح جداً",
            "comfort_score": min(98, max(78, 95 - int(abs(feels_c - 22.5) * 2.5))),
        }
        outfit = [
            "ملابس قطنية أو كتان خفيفة ومريحة تسمح بالتهوية",
            "نظارة شمسية وقبعة خفيفة إذا كانت الشمس مباشرة",
            "حذاء مريح للمشي أو التنقل اليومي",
        ]
        activities = [
            "أفضل وقت للخروج، المشي الطويل، التمارين الخارجية، والسفر",
            "مثالي للجلسات المفتوحة والأنشطة الاجتماعية",
        ]
        hydration_liters = 2.4
    elif feels_c <= 34:
        theme = {
            "bg_top": "#2c1808",
            "bg_bottom": "#0b0603",
            "accent": "#fbbf24",
            "accent_2": "#fb923c",
            "badge": "☀️ دافئ إلى حار نسبياً",
            "comfort_score": max(35, int(75 - (feels_c - 27) * 5.5)),
        }
        outfit = [
            "ملابس فضفاضة بألوان فاتحة وخامات قطنية أو كتانية باردة",
            "تجنب الأقمشة الصناعية الثقيلة أو الداكنة الماصة للحرارة",
            "واقي شمس + نظارة شمسية + زجاجة ماء معك باستمرار",
        ]
        activities = [
            "يفضل تأجيل التمارين الشاقة إلى الصباح الباكر أو بعد الغروب",
            "مناسب للتنقل بين أماكن مكيفة أو مظللة",
        ]
        hydration_liters = 3.0
    else:
        theme = {
            "bg_top": "#330d0c",
            "bg_bottom": "#0d0304",
            "accent": "#f87171",
            "accent_2": "#fb923c",
            "badge": "🔥 حار جداً / إجهاد حراري محتمل",
            "comfort_score": max(10, int(35 - (feels_c - 34) * 3.5)),
        }
        outfit = [
            "أخف وأوسع ملابس ممكنة بلون فاتح جداً مع تهوية عالية",
            "قبعة واسعة أو مظلة شمسية عند الخروج الاضطراري",
            "حذاء مريح جيد التهوية وتجنب الطبقات المتعددة",
        ]
        activities = [
            "البقاء في أماكن مكيفة أو جيدة التهوية وتجنب الشمس المباشرة",
            "تأجيل الأنشطة البدنية الخارجية وتقسيم المهام لفترات قصيرة",
        ]
        hydration_liters = 3.6

    # تعديل إضافي حسب النشاط والرطوبة
    activity_note = ""
    if activity == "تمرين رياضي":
        hydration_liters = round(hydration_liters + 0.6, 1)
        activity_note = "بما أن النشاط **تمرين رياضي**، أضفنا +0.6 لتر للسوائل؛ ابدأ الإحماء تدريجياً وراقب نبضك."
    elif activity == "سفر وتنقل":
        activity_note = "للـ**سفر والتنقل**، اعتمد ملابس بطبقات يسهل تعديلها بين السيارة/المواصلات والهواء الخارجي."
    elif activity == "جلسة خارجية":
        activity_note = "لـ**جلسة خارجية**، راعِ اتجاه الرياح ووجود الظل؛ نسمة هواء خفيفة ترفع الراحة عند ارتفاع الحرارة."
    else:
        activity_note = "لـ**مشي خفيف**، اختر مساراً مريحاً وحافظ على وتيرة ثابتة دون إجهاد."

    humidity_note = ""
    if humidity >= 70 and feels_c >= 25:
        humidity_note = "الرطوبة مرتفعة، مما يبطئ تبخر العرق ويجعل الجو أثقل من رقمه الحقيقي."
    elif humidity <= 25:
        humidity_note = "الهواء جاف نسبياً؛ يُنصح بترطيب الجلد وشرب الماء بانتظام."
    else:
        humidity_note = "مستوى الرطوبة ضمن نطاق متوازن نسبياً."

    wind_note = (
        "الرياح نشطة وقد تزيد الإحساس بالبرودة أو تثير الغبار."
        if wind_kmh >= 25
        else "سرعة الرياح هادئة إلى معتدلة."
    )

    return {
        "theme": theme,
        "outfit": outfit,
        "activities": activities,
        "hydration_liters": hydration_liters,
        "activity_note": activity_note,
        "humidity_note": humidity_note,
        "wind_note": wind_note,
    }


# --- الشريط الجانبي (Sidebar) للتحكم السريع والسيناريوهات ---
with st.sidebar:
    st.markdown("## 🎛️ لوحة التحكم السريعة")
    preset = st.selectbox(
        "سيناريوهات جاهزة للتجربة الفورية:",
        [
            "تخصيص يدوي",
            "❄️ صباح شتوي بارد (8°C)",
            "🌿 ربيع مثالي للمشي (23°C)",
            "🏖️ صيف ساحلي رطب (31°C)",
            "🔥 موجة حر شديدة (41°C)",
        ],
    )

    if preset == "❄️ صباح شتوي بارد (8°C)":
        st.session_state.temp_c = 8.0
        st.session_state.humidity = 65
        st.session_state.wind_kmh = 22
    elif preset == "🌿 ربيع مثالي للمشي (23°C)":
        st.session_state.temp_c = 23.0
        st.session_state.humidity = 48
        st.session_state.wind_kmh = 10
    elif preset == "🏖️ صيف ساحلي رطب (31°C)":
        st.session_state.temp_c = 31.0
        st.session_state.humidity = 76
        st.session_state.wind_kmh = 14
    elif preset == "🔥 موجة حر شديدة (41°C)":
        st.session_state.temp_c = 41.0
        st.session_state.humidity = 30
        st.session_state.wind_kmh = 18

    st.divider()
    st.markdown("### 🔄 محول وحدات سريع")
    ref_c = st.session_state.temp_c
    st.write(f"**مئوية (°C):** `{ref_c:.1f} °C`")
    st.write(f"**فهرنهايت (°F):** `{(ref_c * 9/5) + 32:.1f} °F`")
    st.write(f"**كلفن (K):** `{ref_c + 273.15:.2f} K`")

    st.divider()
    if st.button("🗑️ مسح سجل القراءات"):
        st.session_state.history = []
        st.rerun()

# --- مدخلات المستخدم الرئيسية ---
col_in1, col_in2, col_in3, col_in4 = st.columns([1.3, 1, 1, 1.2])
with col_in1:
    temp_c = st.slider(
        "درجة الحرارة (°C)",
        min_value=-30.0,
        max_value=55.0,
        value=float(st.session_state.temp_c),
        step=0.5,
    )
with col_in2:
    humidity = st.slider(
        "الرطوبة (%)",
        min_value=5,
        max_value=100,
        value=int(st.session_state.humidity),
        step=1,
    )
with col_in3:
    wind_kmh = st.slider(
        "الرياح (كم/س)",
        min_value=0,
        max_value=80,
        value=int(st.session_state.wind_kmh),
        step=1,
    )
with col_in4:
    activity = st.selectbox(
        "النشاط المخطط",
        ["مشي خفيف", "تمرين رياضي", "سفر وتنقل", "جلسة خارجية"],
    )

st.session_state.temp_c = temp_c
st.session_state.humidity = humidity
st.session_state.wind_kmh = wind_kmh

feels_c = compute_feels_like(temp_c, humidity, wind_kmh)
temp_f = (temp_c * 9 / 5) + 32
feels_f = (feels_c * 9 / 5) + 32
profile = get_climate_profile(feels_c, humidity, wind_kmh, activity)
theme = profile["theme"]

# --- تطبيق الثيم الديناميكي والتنسيقات ---
st.markdown(
    f"""
    <style>
        .stApp {{
            background: radial-gradient(circle at top right, {theme["bg_top"]} 0%, {theme["bg_bottom"]} 75%);
            color: #f8fafc;
            direction: rtl;
        }}
        .hero-box {{
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.88), rgba(30, 41, 59, 0.72));
            border: 1px solid {theme["accent"]}55;
            border-radius: 24px;
            padding: 24px 28px;
            box-shadow: 0 16px 40px rgba(0, 0, 0, 0.45);
            margin-bottom: 18px;
        }}
        .hero-title {{
            font-size: 2.1rem;
            font-weight: 900;
            background: linear-gradient(90deg, {theme["accent"]}, {theme["accent_2"]}, #f8fafc);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 6px;
        }}
        .status-pill {{
            display: inline-block;
            background: {theme["accent"]}22;
            border: 1px solid {theme["accent"]}88;
            color: #f8fafc;
            padding: 6px 14px;
            border-radius: 999px;
            font-weight: 700;
            font-size: 0.92rem;
            margin-top: 6px;
        }}
        .glass-card {{
            background: rgba(15, 23, 42, 0.78);
            border: 1px solid rgba(148, 163, 184, 0.22);
            border-top: 4px solid {theme["accent"]};
            border-radius: 20px;
            padding: 20px;
            margin-bottom: 14px;
            box-shadow: 0 10px 24px rgba(0, 0, 0, 0.28);
        }}
        .card-title {{
            font-size: 1.15rem;
            font-weight: 800;
            color: {theme["accent"]};
            margin-bottom: 10px;
        }}
        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 12px;
            margin: 14px 0 20px 0;
        }}
        @media (max-width: 768px) {{
            .kpi-grid {{
                grid-template-columns: repeat(2, 1fr);
            }}
        }}
        .kpi-card {{
            background: rgba(15, 23, 42, 0.85);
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
        .kpi-value {{
            font-size: 1.45rem;
            font-weight: 900;
            color: #f8fafc;
        }}
        .kpi-sub {{
            font-size: 0.8rem;
            color: {theme["accent"]};
            margin-top: 4px;
            font-weight: 600;
        }}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- الترويسة ---
st.markdown(
    f"""
    <div class="hero-box">
        <div class="hero-title">🌡️ AetherPulse — مستشار الحرارة والراحة الذكي</div>
        <div style="color: #cbd5e1; font-size: 1rem;">
            تحليل فوري للإحساس الحراري، مؤشر الراحة اليومية، توصيات الملابس والأنشطة، خطة الترطيب، ومقارنة السيناريوهات.
        </div>
        <div class="status-pill">{theme["badge"]} &nbsp;|&nbsp; مؤشر الراحة: {theme["comfort_score"]}%</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- مؤشرات الأداء الرئيسية (KPIs) ---
st.markdown(
    f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-label">الحرارة المقاسة</div>
            <div class="kpi-value">{temp_c:.1f} °C</div>
            <div class="kpi-sub">{temp_f:.1f} °F</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">الإحساس الحراري (Feels Like)</div>
            <div class="kpi-value">{feels_c:.1f} °C</div>
            <div class="kpi-sub">{feels_f:.1f} °F</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">مؤشر الراحة</div>
            <div class="kpi-value">{theme["comfort_score"]}/100</div>
            <div class="kpi-sub">{profile["humidity_note"][:28]}...</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-label">الترطيب المقترح</div>
            <div class="kpi-value">{profile["hydration_liters"]} لتر</div>
            <div class="kpi-sub">حوالي {int(round(profile["hydration_liters"] / 0.25))} كوب ماء</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# شريط مؤشر الراحة المرئي
st.progress(theme["comfort_score"] / 100, text=f"مستوى ملاءمة الجو للراحة اليومية: {theme['comfort_score']}%")

# زر حفظ القراءة في السجل
c_save1, c_save2 = st.columns([2, 1])
with c_save1:
    label_input = st.text_input(
        "تسمية القياس (اختياري لحفظه في السجل):",
        placeholder="مثال: خروج المساء، جولة الكورنيش، مكتب...",
    )
with c_save2:
    st.markdown("<div style='height: 28px;'></div>", unsafe_allow_html=True)
    if st.button("💾 حفظ في السجل", use_container_width=True):
        st.session_state.history.insert(
            0,
            {
                "الوقت": datetime.now().strftime("%I:%M %p"),
                "المكان / السيناريو": label_input.strip() or f"قياس ({activity})",
                "الحرارة (°C)": temp_c,
                "الإحساس (°C)": feels_c,
                "الرطوبة (%)": humidity,
                "النشاط": activity,
                "التقييم": theme["badge"],
            },
        )
        st.success("تم حفظ القياس في السجل بنجاح!")

st.markdown("---")

# --- التبويبات الرئيسية ---
tab1, tab2, tab3, tab4 = st.tabs(
    [
        "🧥 الملابس والأنشطة",
        "💧 خطة الترطيب والبيئة",
        "📊 مقارنة السيناريوهات",
        "🗂️ سجل القراءات",
    ]
)

with tab1:
    col_a, col_b = st.columns(2)
    with col_a:
        items_html = "".join([f"<li style='margin-bottom: 8px;'>{item}</li>" for item in profile["outfit"]])
        st.markdown(
            f"""
            <div class="glass-card">
                <div class="card-title">🧥 توصية الملابس المثالية</div>
                <ul style="padding-right: 18px; color: #e2e8f0; line-height: 1.7;">
                    {items_html}
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col_b:
        act_html = "".join([f"<li style='margin-bottom: 8px;'>{act}</li>" for act in profile["activities"]])
        st.markdown(
            f"""
            <div class="glass-card">
                <div class="card-title">🏃 الأنشطة المقترحة</div>
                <ul style="padding-right: 18px; color: #e2e8f0; line-height: 1.7;">
                    {act_html}
                </ul>
                <div style="margin-top: 12px; padding-top: 10px; border-top: 1px solid rgba(148,163,184,0.2); color: #cbd5e1;">
                    {profile["activity_note"]}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

with tab2:
    st.markdown(
        f"""
        <div class="glass-card">
            <div class="card-title">💧 دليل الترطيب والعوامل البيئية</div>
            <p style="color: #e2e8f0; font-size: 1rem; line-height: 1.7;">
                بناءً على إحساس حراري قدره <strong>{feels_c:.1f} °C</strong> ونشاط <strong>{activity}</strong>،
                يُقترح شرب حوالي <strong>{profile["hydration_liters"]} لتر</strong> من الماء على مدار اليوم موزعة على فترات منتظمة.
            </p>
            <ul style="padding-right: 18px; color: #cbd5e1; line-height: 1.8;">
                <li><strong>الرطوبة:</strong> {profile["humidity_note"]}</li>
                <li><strong>الرياح:</strong> {profile["wind_note"]}</li>
                <li><strong>ملاحظة ذكية:</strong> قس الإحساس الحراري وليس الرقم الخام فقط؛ فارتفاع الرطوبة أو نشاط الرياح يغيّر تجربة الجو فعلياً.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

with tab3:
    st.markdown("### ⚖️ مقارنة فورية لدرجات حرارة مختلفة بنفس الرطوبة والرياح")
    comp_temps = [12.0, 20.0, 25.0, 32.0, 39.0, temp_c]
    comp_temps = sorted(list({round(t, 1) for t in comp_temps}))

    comp_rows = []
    for t in comp_temps:
        fl = compute_feels_like(t, humidity, wind_kmh)
        prof = get_climate_profile(fl, humidity, wind_kmh, activity)
        comp_rows.append(
            {
                "الحرارة (°C)": t,
                "الإحساس (°C)": fl,
                "الفهرنهايت (°F)": round((t * 9 / 5) + 32, 1),
                "مؤشر الراحة (%)": prof["theme"]["comfort_score"],
                "الترطيب (لتر)": prof["hydration_liters"],
                "الحالة": prof["theme"]["badge"],
            }
        )

    df_comp = pd.DataFrame(comp_rows)
    st.dataframe(df_comp, use_container_width=True, hide_index=True)

    st.markdown("#### 📈 مقارنة الإحساس الحراري ومؤشر الراحة")
    chart_df = df_comp.set_index("الحرارة (°C)")[["الإحساس (°C)", "مؤشر الراحة (%)"]]
    st.bar_chart(chart_df, height=280)

with tab4:
    st.markdown("### 🗂️ سجل القياسات المحفوظة")
    if st.session_state.history:
        df_hist = pd.DataFrame(st.session_state.history)
        st.dataframe(df_hist, use_container_width=True, hide_index=True)
        csv_data = df_hist.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            label="📥 تحميل السجل بصيغة CSV",
            data=csv_data,
            file_name="temperature_advisor_history.csv",
            mime="text/csv",
        )
    else:
        st.info("لا توجد قياسات محفوظة حالياً. احفظ قراءة من الأعلى لتظهر هنا.")
                
