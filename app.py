import streamlit as st
import plotly.express as px
from services.nhu_cau_service import get_overview

st.set_page_config(
    page_title="IT Job Market Analytics",
    page_icon="💼",
    layout="wide"
)

from dashboard.ui import apply_style
apply_style()


st.title("💼 IT Job Market Analytics")

st.write(
    "Phân tích nhu cầu và mức lương lao động IT "
    "tại Mỹ dựa trên dữ liệu H-1B LCA."
)

st.caption("Giai đoạn nghiên cứu: 2020–2024")

# 1. Tổng quan thị trường
result = get_overview()
overview = result["overview"]

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Số hồ sơ",
    f"{int(overview['so_ho_so']):,}"
)

c2.metric(
    "Nhóm nghề IT",
    len(result["groups"])
)

c3.metric(
    "Tên doanh nghiệp",
    f"{int(overview['so_ten_doanh_nghiep']):,}"
)

c4.metric(
    "Mã bang/khu vực",
    int(overview["so_ma_bang"])
)

st.caption("Thống kê tổng quan trên toàn bộ dữ liệu.")

st.divider()

# 2. Biểu đồ tổng quan
left, right = st.columns(2)

with left:
    fig = px.line(
        result["yearly"],
        x="received_year",
        y="so_ho_so",
        markers=True,
        title="Xu hướng nhu cầu lao động IT",
        labels={
            "received_year": "Năm",
            "so_ho_so": "Số hồ sơ"
        },
        color_discrete_sequence=["#2563EB"]
    )

    fig.update_xaxes(dtick=1)
    st.plotly_chart(fig)
    st.caption("Cùng kỳ tháng 1–9, 2020–2024.")

with right:
    fig = px.bar(
        result["groups"],
        x="so_ho_so",
        y="job_group",
        orientation="h",
        title="Nhu cầu theo nhóm nghề",
        labels={
            "so_ho_so": "Số hồ sơ",
            "job_group": "Nhóm nghề"
        },
        color_discrete_sequence=["#2563EB"]
    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(fig)
    st.caption("Phạm vi: Toàn bộ dữ liệu.")

# 3. Điều hướng chức năng
st.divider()
st.subheader("Khám phá thị trường lao động IT")

c1, c2 = st.columns(2)

with c1:
    with st.container(border=True):
        st.subheader("📊 Phân tích nhu cầu")
        st.write(
            "Khám phá nhóm nghề, xu hướng, "
            "doanh nghiệp và khu vực."
        )
        st.page_link(
            "pages/1_PHÂN_TÍCH_NHU_CẦU.py",
            label="Khám phá thị trường"
        )

    with st.container(border=True):
        st.subheader("📈 Phân tích lương")
        st.write(
            "Tìm hiểu biến động mức lương "
            "theo năm và cấp bậc."
        )
        st.page_link(
            "pages/3_PHÂN_TÍCH_LƯƠNG.py",
            label="Khám phá mức lương"
        )

with c2:
    with st.container(border=True):
        st.subheader("🔎 Tra cứu nghề nghiệp")
        st.write(
            "Tìm hiểu nhu cầu và xu hướng "
            "của nhóm nghề bạn quan tâm."
        )
        st.page_link(
            "pages/2_TRA_CỨU_NGHỀ_NGHIỆP.py",
            label="Bắt đầu tra cứu"
        )

    with st.container(border=True):
        st.subheader("🤖 Dự đoán lương")
        st.write(
            "Ước tính mức lương bằng "
            "mô hình Linear Regression."
        )
        st.page_link(
            "pages/4_DỰ_ĐOÁN_LƯƠNG.py",
            label="Thử dự đoán"
        )

# 4. Thông tin hệ thống
st.divider()

st.subheader("Thông tin dữ liệu")

st.page_link(
    "pages/5_KIỂM_ĐỊNH_DỮ_LIỆU.py",
    label="Xem kết quả kiểm định dữ liệu"
)

st.info(
    "Số hồ sơ H-1B LCA là chỉ báo nhu cầu lao động, "
    "không phải số người thực tế được tuyển dụng."
)

st.caption(
    "Công nghệ: Python · PySpark · Parquet · Pandas · "
    "Plotly · Spark MLlib · Streamlit"
)
