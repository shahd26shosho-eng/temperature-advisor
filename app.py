import streamlit as st

st.set_page_config(
    page_title="Temperature Advisor",
    page_icon="🌡️",
    layout="centered"
)

st.title("🌡️ Temperature Advisor System")
st.write("أدخل درجة الحرارة بالدرجة المئوية للحصول على النصيحة المناسبة.")

temp = st.number_input("Enter temperature in °C:", value=25.0, step=0.5)

if st.button("Get Advice"):
    if temp >= 35:
        st.error("🔥 Very Hot Weather: Stay indoors, avoid direct sun, and drink plenty of water.")
    elif temp >= 20:
        st.success("🌤️ Nice Weather: Light and comfortable clothes are suitable.")
    else:
        st.info("❄️ Cold Weather: Wear a warm jacket.")
      
