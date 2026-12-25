import streamlit as st

st.set_page_config(
    page_title="IT Job Market & Salary Analysis",
    page_icon="💼",
    layout="wide"
)

st.title("💼 Phân tích Thị trường & Dự đoán Lương ngành IT (H-1B 2020–2024)")
st.markdown("""
Chào mừng đến với Dashboard phân tích dữ liệu lớn ngành Công nghệ Thông tin tại Mỹ giai đoạn **2020 – 2024**.

Hãy chọn các mục ở **thanh menu bên trái (Sidebar)** để xem chi tiết:
1. **📊 Phân tích thị trường:** Xu hướng tuyển dụng, nhóm ngành, bang và công ty hàng đầu.
2. **📈 Phân tích lương:** Biến động lương trung vị/trung bình theo năm và theo cấp bậc kinh nghiệm.
3. **🤖 Dự đoán lương (ML):** Ước tính mức lương bằng mô hình *Linear Regression (PySpark MLlib)*.
""")

st.divider()
col1, col2, col3 = st.columns(3)
col1.info("**Công nghệ xử lý:**\nPySpark, Hadoop, Parquet")
col2.success("**Phân tích & Trực quan:**\nPandas, Plotly, Matplotlib/Seaborn")
col3.warning("**Mô hình dự đoán:**\nSpark MLlib (Linear Regression)")