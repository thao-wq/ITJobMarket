import streamlit as st
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


# 1. Ten hien thi nhom nghe
JOB_LABELS = {
    "Software Development": "Phát triển phần mềm",
    "Data & AI": "Dữ liệu và AI",
    "Cybersecurity": "An ninh mạng",
    "Database": "Cơ sở dữ liệu",
    "Hardware & Embedded": "Phần cứng và hệ thống nhúng",
    "IT Management": "Quản lý CNTT",
    "Network & Infrastructure": "Mạng và hạ tầng",
    "Software Testing & QA": "Kiểm thử phần mềm",
    "Systems & Architecture": "Hệ thống và kiến trúc",
    "Other IT": "Các nghề IT khác"
}


# 2. Ten hien thi cac bang va khu vuc
STATE_LABELS = {
    "AL": "Alabama",
    "AK": "Alaska",
    "AZ": "Arizona",
    "AR": "Arkansas",
    "CA": "California",
    "CO": "Colorado",
    "CT": "Connecticut",
    "DE": "Delaware",
    "DC": "District of Columbia",
    "FL": "Florida",
    "GA": "Georgia",
    "HI": "Hawaii",
    "ID": "Idaho",
    "IL": "Illinois",
    "IN": "Indiana",
    "IA": "Iowa",
    "KS": "Kansas",
    "KY": "Kentucky",
    "LA": "Louisiana",
    "ME": "Maine",
    "MD": "Maryland",
    "MA": "Massachusetts",
    "MI": "Michigan",
    "MN": "Minnesota",
    "MS": "Mississippi",
    "MO": "Missouri",
    "MT": "Montana",
    "NE": "Nebraska",
    "NV": "Nevada",
    "NH": "New Hampshire",
    "NJ": "New Jersey",
    "NM": "New Mexico",
    "NY": "New York",
    "NC": "North Carolina",
    "ND": "North Dakota",
    "OH": "Ohio",
    "OK": "Oklahoma",
    "OR": "Oregon",
    "PA": "Pennsylvania",
    "RI": "Rhode Island",
    "SC": "South Carolina",
    "SD": "South Dakota",
    "TN": "Tennessee",
    "TX": "Texas",
    "UT": "Utah",
    "VT": "Vermont",
    "VA": "Virginia",
    "WA": "Washington",
    "WV": "West Virginia",
    "WI": "Wisconsin",
    "WY": "Wyoming",
    "PR": "Puerto Rico",
    "GU": "Guam",
    "VI": "U.S. Virgin Islands",
    "MP": "Northern Mariana Islands",
    "AS": "American Samoa"
}


# 3. Viet hoa ten cot
COLUMN_LABELS = {
    "job_group": "Nhóm nghề",
    "JOB_TITLE": "Chức danh",
    "SOC_TITLE": "Tên nghề SOC",
    "EMPLOYER_NAME": "Tên doanh nghiệp",
    "WORKSITE_STATE": "Bang/khu vực",
    "WORKSITE_CITY": "Thành phố",
    "received_year": "Năm",
    "received_month": "Tháng",
    "so_ho_so": "Số hồ sơ",
    "so_ban_ghi": "Số bản ghi",
    "nam_truoc": "Năm trước",
    "chenh_lech": "Chênh lệch số hồ sơ",
    "tang_truong_pct": "Tăng trưởng (%)",
    "ty_trong_pct": "Tỷ trọng (%)",
    "trang_thai": "Trạng thái"
}


# 4. Dinh dang so lieu
def format_number(value):
    if pd.isna(value):
        return "—"

    return f"{value:,.0f}".replace(",", ".")


def format_percent(value):
    if pd.isna(value):
        return "—"

    return f"{value:.2f}".replace(".", ",") + "%"


def format_money(value):
    return f"{format_number(value)} USD/năm"


# 5. Ten hien thi nghe va khu vuc
def job_label(value):
    if value in JOB_LABELS:
        return f"{JOB_LABELS[value]} ({value})"

    return value


def state_label(value):
    if value in STATE_LABELS:
        return f"{STATE_LABELS[value]} ({value})"

    return value


# 6. Chuan hoa bang hien thi
def display_table(df):

    data = df.copy()

    if "job_group" in data.columns:
        data["job_group"] = data["job_group"].map(job_label)

    if "WORKSITE_STATE" in data.columns:
        data["WORKSITE_STATE"] = data["WORKSITE_STATE"].map(
            state_label
        )

    data = data.rename(columns=COLUMN_LABELS)

    st.dataframe(data, hide_index=True)


# 7. Tieu de trang
def page_header(title, description, scope=None):

    st.title(title)
    st.write(description)

    if scope:
        st.caption(f"Phạm vi dữ liệu: {scope}")


# 8. Ghi chu pham vi nghien cuu
def demand_note():

    st.caption(
        "Số hồ sơ H-1B LCA là chỉ báo nhu cầu sử dụng "
        "lao động trong phạm vi nghiên cứu, không phải "
        "số người được tuyển dụng thực tế."
    )


# 9. Ap dung giao dien chung
def apply_style():

    css = (BASE_DIR / "assets" / "style.css").read_text(
        encoding="utf-8"
    )

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )

    with st.sidebar:

        st.markdown("## IT Job Market")
        st.caption("Dữ liệu H-1B LCA · 2020–2024")

        st.page_link(
            "app.py",
            label="Trang chủ",
            icon="🏠"
        )

        st.page_link(
            "pages/1_PHÂN_TÍCH_NHU_CẦU.py",
            label="Phân tích nhu cầu",
            icon="📊"
        )

        st.page_link(
            "pages/2_TRA_CỨU_NGHỀ_NGHIỆP.py",
            label="Tra cứu nghề nghiệp",
            icon="🔎"
        )

        st.page_link(
            "pages/3_PHÂN_TÍCH_LƯƠNG.py",
            label="Phân tích lương",
            icon="📈"
        )

        st.page_link(
            "pages/4_DỰ_ĐOÁN_LƯƠNG.py",
            label="Dự đoán lương",
            icon="💰"
        )

        st.page_link(
            "pages/5_KIỂM_ĐỊNH_DỮ_LIỆU.py",
            label="Kiểm định dữ liệu",
            icon="🛡️"
        )

        st.divider()
        st.caption("Đồ án Phân tích dữ liệu lớn")
        st.caption("Trường Đại học Quy Nhơn")