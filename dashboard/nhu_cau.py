
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

from dashboard.ui import (
    page_header, format_number, format_percent,
    job_label, state_label, display_table, demand_note
)

# 1. Doc du lieu
BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "Data" / "04_reports"
PERIOD = "Tháng 1–9 hằng năm, giai đoạn 2020–2024"

LABELS = {
    "job_group": "Nhóm nghề",
    "JOB_TITLE": "Chức danh",
    "SOC_TITLE": "Tên nghề SOC",
    "WORKSITE_STATE": "Bang/khu vực",
    "WORKSITE_CITY": "Thành phố",
    "EMPLOYER_NAME": "Doanh nghiệp",
    "received_year": "Năm",
    "so_ho_so": "Số hồ sơ H-1B LCA",
    "tang_truong_pct": "Tăng trưởng (%)"
}


@st.cache_data
def load_data(name):
    return pd.read_parquet(REPORT_DIR / f"{name}.parquet")


# 2. Chuan hoa du lieu hien thi
def prepare_chart(df):
    data = df.copy()

    if "job_group" in data.columns:
        data["job_group"] = data["job_group"].map(job_label)

    if "WORKSITE_STATE" in data.columns:
        data["WORKSITE_STATE"] = data["WORKSITE_STATE"].map(state_label)

    return data


# 3. Hien thi bieu do
def show_chart(fig):
    fig.update_layout(
        separators=",.",
        margin=dict(l=10, r=40, t=30, b=20)
    )
    st.plotly_chart(fig)


# 4. Hien thi bang chi tiet
def show_details(df):
    with st.expander("Xem bảng số liệu chi tiết"):
        display_table(df)


# 5. Chon so ket qua
def select_top(key):
    return st.selectbox(
        "Số kết quả muốn xem",
        [5, 10, 15, 20, 30],
        index=1,
        format_func=lambda n: f"Top {n}",
        key=key
    )


# 6. Bieu do xep hang
def show_top(df, column, top_n, title):
    data = df.nlargest(top_n, "so_ho_so")

    if data.empty:
        st.warning("Không có dữ liệu phù hợp.")
        return

    chart = prepare_chart(data)

    st.subheader(title)
    st.caption("Xếp hạng theo số hồ sơ từ cao xuống thấp.")

    fig = px.bar(
        chart, x="so_ho_so", y=column,
        orientation="h", labels=LABELS,
        text=chart["so_ho_so"].map(format_number),
        color_discrete_sequence=["#2563EB"]
    )

    fig.update_traces(textposition="outside", cliponaxis=False)
    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        yaxis_title=None,
        height=max(350, len(chart) * 40 + 100)
    )

    show_chart(fig)

    first = chart.iloc[0]
    st.write(
        f"**Kết quả:** {first[column]} đứng đầu "
        f"với {format_number(first['so_ho_so'])} hồ sơ."
    )

    show_details(data)


# 7. Bieu do xu huong
def show_trend(df, color=None, line_dash=None):
    fig = px.line(
        prepare_chart(df),
        x="received_year", y="so_ho_so",
        color=color, line_dash=line_dash,
        markers=True, labels=LABELS
    )
    fig.update_xaxes(dtick=1, tickformat="d")
    show_chart(fig)


# 8. Giao dien chinh
def show_nhu_cau():

    page_header(
        "Phân tích nhu cầu lao động IT",
        "Tìm hiểu nhóm nghề, xu hướng và khu vực "
        "có nhu cầu sử dụng lao động IT tại Hoa Kỳ.",
        "Hồ sơ H-1B LCA, giai đoạn 2020–2024"
    )
    demand_note()

    page = st.selectbox(
        "Bạn muốn tìm hiểu nội dung nào?",
        [
            "Tổng quan",
            "Nhóm nghề và chức danh",
            "Xu hướng theo thời gian",
            "Khu vực và doanh nghiệp",
            "Phân tích đa chiều"
        ]
    )

    st.divider()

    # 8.1. Tong quan
    if page == "Tổng quan":

        st.header("Quy mô dữ liệu thị trường IT")
        st.caption("Phạm vi: Toàn bộ dữ liệu sau tiền xử lý.")

        overview = load_data("thong_ke_tong_quan").iloc[0]
        groups = load_data("nhu_cau_nhom_nghe")

        metrics = {
            "Số hồ sơ phân biệt": overview["so_ho_so"],
            "Số bản ghi": overview["so_ban_ghi"],
            "Nhóm nghề IT": len(groups),
            "Chức danh khác nhau": overview["so_chuc_danh"],
            "Tên doanh nghiệp": overview["so_ten_doanh_nghiep"],
            "Mã bang/khu vực": overview["so_ma_bang"]
        }

        for i, (label, value) in enumerate(metrics.items()):
            if i % 3 == 0:
                cols = st.columns(3)
            cols[i % 3].metric(label, format_number(value))

        st.caption(
            "Một hồ sơ có thể có nhiều bản ghi, "
            "chẳng hạn khi có nhiều địa điểm làm việc."
        )

        show_top(groups, "job_group", 10,
                 "Nhu cầu theo nhóm nghề IT")

    # 8.2. Nhom nghe va chuc danh
    elif page == "Nhóm nghề và chức danh":

        st.header("Những nghề IT nào có nhiều hồ sơ nhất?")
        st.caption("Phạm vi: Toàn bộ dữ liệu.")

        options = {
            "Nhóm nghề": ("nhu_cau_nhom_nghe", "job_group"),
            "Chức danh": ("nhu_cau_chuc_danh", "JOB_TITLE"),
            "Tên nghề SOC": ("nhu_cau_soc", "SOC_TITLE")
        }

        choice = st.radio(
            "Cách phân loại nghề nghiệp",
            list(options), horizontal=True
        )

        if choice == "Tên nghề SOC":
            st.caption("SOC là hệ thống phân loại nghề nghiệp của Hoa Kỳ.")
        elif choice == "Chức danh":
            st.caption("Tên công việc do doanh nghiệp khai báo.")
        else:
            st.caption("10 nhóm nghề IT được phân loại trong đề tài.")

        name, column = options[choice]
        df = load_data(name)

        keyword = st.text_input(
            "Tìm tên nghề hoặc chức danh",
            placeholder="Ví dụ: Software, Data..."
        )

        search = df[column].astype("string")
        if column == "job_group":
            search = search.map(job_label)

        df = df[search.str.contains(
            keyword, case=False, na=False, regex=False
        )]

        show_top(df, column, select_top("job_top"),
                 f"Xếp hạng theo {choice.lower()}")

    # 8.3. Xu huong
    elif page == "Xu hướng theo thời gian":

        st.header("Nhu cầu lao động đang tăng hay giảm?")
        st.caption(PERIOD)

        st.write(
            "So sánh cùng kỳ 9 tháng đầu năm "
            "để bảo đảm thống nhất phạm vi thời gian."
        )

        yearly = load_data("xu_huong_theo_nam")
        groups = load_data("xu_huong_nhom_nghe")

        st.subheader("1. Xu hướng tổng số hồ sơ")
        show_trend(yearly.sort_values("received_year"))
        show_details(yearly)

        st.subheader("2. So sánh giữa các nhóm nghề")

        selected = st.multiselect(
            "Chọn nhóm nghề muốn so sánh",
            sorted(groups["job_group"].unique()),
            default=["Software Development", "Data & AI"],
            format_func=job_label
        )

        df = groups[groups["job_group"].isin(selected)]
        df = df.sort_values("received_year")

        if df.empty:
            st.info("Hãy chọn ít nhất một nhóm nghề.")
        else:
            show_trend(df, color="job_group")

            st.subheader("3. Tăng trưởng số hồ sơ")
            st.caption(
                "So với cùng kỳ năm trước. "
                "Số dương là tăng, số âm là giảm."
            )

            fig = px.bar(
                prepare_chart(df),
                x="received_year", y="tang_truong_pct",
                color="job_group", barmode="group",
                labels=LABELS
            )
            fig.update_xaxes(dtick=1, tickformat="d")
            show_chart(fig)

            show_details(df)

    # 8.4. Khu vuc va doanh nghiep
    elif page == "Khu vực và doanh nghiệp":

        st.header("Nhu cầu lao động tập trung ở đâu?")
        st.caption(PERIOD)

        options = {
            "Bang/khu vực": ("nhu_cau_theo_bang", "WORKSITE_STATE"),
            "Thành phố": ("nhu_cau_theo_thanh_pho", "WORKSITE_CITY"),
            "Doanh nghiệp": ("nhu_cau_theo_doanh_nghiep", "EMPLOYER_NAME")
        }

        choice = st.radio(
            "Đối tượng muốn phân tích",
            list(options), horizontal=True
        )

        name, column = options[choice]
        df = load_data(name)

        if choice == "Thành phố":
            state = st.selectbox(
                "Chọn bang/khu vực làm việc",
                sorted(df["WORKSITE_STATE"].dropna().unique()),
                format_func=state_label
            )
            df = df[df["WORKSITE_STATE"] == state]

        show_top(df, column, select_top("region_top"),
                 f"{choice} có nhiều hồ sơ nhất")

    # 8.5. Phan tich da chieu
    elif page == "Phân tích đa chiều":

        st.header("So sánh theo nghề, khu vực và năm")
        st.caption(PERIOD)
        st.write("Chọn các điều kiện bên dưới để so sánh nhu cầu.")

        df = load_data("nhu_cau_da_chieu")
        pivot = load_data("nhu_cau_pivot")

        c1, c2, c3 = st.columns(3)

        with c1:
            states = st.multiselect(
                "Bang/khu vực",
                sorted(df["WORKSITE_STATE"].unique()),
                default=["CA", "TX"],
                format_func=state_label
            )

        with c2:
            groups = st.multiselect(
                "Nhóm nghề",
                sorted(df["job_group"].unique()),
                default=["Data & AI"],
                format_func=job_label
            )

        with c3:
            available_years = sorted(df["received_year"].unique())
            years = st.multiselect(
                "Năm tiếp nhận hồ sơ",
                available_years,
                default=available_years
            )

        filtered = df[
            df["WORKSITE_STATE"].isin(states) &
            df["job_group"].isin(groups) &
            df["received_year"].isin(years)
        ].sort_values("received_year")

        if filtered.empty:
            st.warning("Hãy chọn các điều kiện có dữ liệu.")
        else:
            show_trend(filtered, "WORKSITE_STATE", "job_group")
            show_details(filtered)

            st.subheader("Bảng so sánh qua các năm")
            st.caption("Mỗi dòng thể hiện một nhóm nghề tại một khu vực.")

            filtered_pivot = pivot[
                pivot["WORKSITE_STATE"].isin(states) &
                pivot["job_group"].isin(groups)
            ]

            columns = ["WORKSITE_STATE", "job_group"] + [
                str(y) for y in sorted(years)
                if str(y) in pivot.columns
            ]

            display_table(filtered_pivot[columns])

    st.divider()
    demand_note()
    st.caption(
        "Không cộng trực tiếp số hồ sơ giữa các khu vực "
        "để suy ra tổng số hồ sơ phân biệt."
    )
