import os
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Phân tích lương", page_icon="📈", layout="wide")

from dashboard.ui import apply_style
apply_style()

st.title("📈 Xu hướng Biến động Lương ngành IT (2020–2024)")

csv_year = "reports/eda/5_bien_dong_luong_theo_nam.csv"
csv_lvl = "reports/eda/6_bien_dong_luong_cap_bac_nam.csv"

if not os.path.exists(csv_year) or not os.path.exists(csv_lvl):
    st.error("Không tìm thấy file CSV trong reports/eda/. Hãy kiểm tra lại đường dẫn!")
    st.stop()

df_year = pd.read_csv(csv_year)
df_lvl = pd.read_csv(csv_lvl)

# Thẻ KPI tổng quan
latest = df_year.iloc[-1]
k1, k2, k3 = st.columns(3)
k1.metric("Năm mới nhất", int(latest["year"]))
k2.metric("Lương trung vị", f"${latest['luong_trung_vi']:,.0f}")
k3.metric("Lương trung bình", f"${latest['luong_trung_binh']:,.0f}")

st.divider()

# Biểu đồ tương tác Plotly
col1, col2 = st.columns(2)
with col1:
    fig1 = px.line(
        df_year,
        x="year",
        y=["luong_trung_vi", "luong_trung_binh"],
        markers=True,
        title="Lương Trung vị vs Trung bình (2020–2024)",
        labels={"value": "USD / năm", "year": "Năm", "variable": "Chỉ số"}
    )
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    fig2 = px.line(
        df_lvl,
        x="year",
        y="luong_trung_vi",
        color="job_level",
        markers=True,
        title="Biến động lương Trung vị theo cấp bậc",
        labels={"luong_trung_vi": "USD / năm", "year": "Năm", "job_level": "Cấp bậc"}
    )
    st.plotly_chart(fig2, use_container_width=True)

st.markdown("### Bảng số liệu chi tiết theo năm")
st.dataframe(df_year, use_container_width=True)