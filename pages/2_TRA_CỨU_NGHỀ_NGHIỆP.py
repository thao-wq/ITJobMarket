import streamlit as st
from dashboard.tra_cuu import show_tra_cuu

st.set_page_config(
    page_title="Tra cứu nghề nghiệp",
    page_icon="🔎",
    layout="wide"
)

from dashboard.ui import apply_style
apply_style()


show_tra_cuu()
