import streamlit as st

from services.nhu_cau_service import get_overview

from dashboard.ui import (
    apply_style,
    format_number,
    demand_note
)


# 1. Cau hinh trang
st.set_page_config(
    page_title="IT Job Market",
    page_icon="💼",
    layout="wide"
)

apply_style()


# 2. Gioi thieu he thong
st.caption("IT JOB MARKET · 2020–2024")

st.title(
    "Phân tích thị trường lao động IT tại Hoa Kỳ"
)

st.write(
    "Khám phá nhu cầu lao động, xu hướng nghề nghiệp, "
    "mức lương và dự đoán mức lương ngành IT "
    "dựa trên dữ liệu H-1B LCA."
)

with st.container(border=True):

    st.markdown("**Về dữ liệu nghiên cứu**")

    st.write(
        "H-1B LCA là dữ liệu hồ sơ điều kiện lao động "
        "liên quan đến việc doanh nghiệp sử dụng "
        "lao động nước ngoài theo diện H-1B tại Hoa Kỳ."
    )

    st.caption(
        "Giai đoạn nghiên cứu: 2020–2024."
    )

    demand_note()


# 3. Thong ke tong quan
st.subheader("Tổng quan dữ liệu nghiên cứu")

result = get_overview()
overview = result["overview"]

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Hồ sơ phân biệt",
    format_number(overview["so_ho_so"])
)

c2.metric(
    "Nhóm nghề IT",
    len(result["groups"])
)

c3.metric(
    "Tên doanh nghiệp",
    format_number(
        overview["so_ten_doanh_nghiep"]
    )
)

c4.metric(
    "Mã bang/khu vực",
    format_number(overview["so_ma_bang"])
)

st.caption(
    "Thống kê trên toàn bộ tập dữ liệu IT "
    "sau tiền xử lý."
)

st.divider()


# 4. Dieu huong chuc nang
st.subheader("Bạn muốn tìm hiểu điều gì?")

st.write(
    "Chọn chức năng phù hợp với thông tin "
    "bạn muốn tìm hiểu."
)

left, right = st.columns(2)

with left:

    with st.container(border=True):

        st.subheader("📊 Phân tích nhu cầu")

        st.write(
            "Nhóm nghề nào có nhiều hồ sơ? "
            "Nhu cầu thay đổi theo thời gian "
            "và khu vực như thế nào?"
        )

        st.page_link(
            "pages/1_PHÂN_TÍCH_NHU_CẦU.py",
            label="Xem phân tích nhu cầu"
        )

    with st.container(border=True):

        st.subheader("📈 Phân tích lương")

        st.write(
            "Mức lương ngành IT thay đổi "
            "theo năm và cấp bậc như thế nào?"
        )

        st.page_link(
            "pages/3_PHÂN_TÍCH_LƯƠNG.py",
            label="Xem phân tích lương"
        )


with right:

    with st.container(border=True):

        st.subheader("🔎 Tra cứu nghề nghiệp")

        st.write(
            "Tìm hiểu nhu cầu, xu hướng, chức danh, "
            "doanh nghiệp và khu vực làm việc "
            "của nhóm nghề bạn quan tâm."
        )

        st.page_link(
            "pages/2_TRA_CỨU_NGHỀ_NGHIỆP.py",
            label="Bắt đầu tra cứu"
        )

    with st.container(border=True):

        st.subheader("💰 Dự đoán lương")

        st.write(
            "Ước tính mức lương năm dựa trên "
            "thông tin công việc bằng mô hình "
            "hồi quy tuyến tính."
        )

        st.page_link(
            "pages/4_DỰ_ĐOÁN_LƯƠNG.py",
            label="Thực hiện dự đoán"
        )


# 5. Kiem dinh du lieu
with st.container(border=True):

    st.subheader("🛡️ Kiểm định dữ liệu")

    st.write(
        "Xem kết quả kiểm tra cấu trúc, "
        "miền giá trị và tính nhất quán của "
        "các bảng phân tích nhu cầu lao động."
    )

    st.page_link(
        "pages/5_KIỂM_ĐỊNH_DỮ_LIỆU.py",
        label="Xem kết quả kiểm định"
    )


# 6. Thong tin he thong
st.divider()


st.caption(
    "Đồ án Phân tích dữ liệu lớn — "
    "Trường Đại học Quy Nhơn."
)
