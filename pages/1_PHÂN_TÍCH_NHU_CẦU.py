import streamlit as st
from dashboard.nhu_cau import show_nhu_cau

st.set_page_config(
    page_title="Phân tích nhu cầu",
    page_icon="📊",
    layout="wide"
)

from dashboard.ui import apply_style
apply_style()


show_nhu_cau()
