import streamlit as st
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def apply_style():

    css = (BASE_DIR / "assets" / "style.css").read_text(
        encoding="utf-8"
    )

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )

    with st.sidebar:
        st.divider()
        st.markdown("### IT Job Market")
        st.caption("H-1B LCA | 2020–2024")
        st.caption("Đồ án Phân tích dữ liệu lớn")
        st.caption("Đại học Quy Nhơn")
