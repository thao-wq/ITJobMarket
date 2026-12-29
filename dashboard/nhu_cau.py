
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# 1. Duong dan du lieu
BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "Data" / "04_reports"

# 2. Doc du lieu
@st.cache_data
def load_data(name):
    return pd.read_parquet(
        REPORT_DIR / f"{name}.parquet"
    )

# 3. Ham hien thi bieu do Top N
def show_top(df, column, top_n, title):
    data = df.nlargest(top_n, "so_ho_so")

    if data.empty:
        st.warning("Không có dữ liệu phù hợp.")
        return

    fig = px.bar(
        data,
        x="so_ho_so",
        y=column,
        orientation="h",
        title=title,
        text="so_ho_so",
        labels={
            "so_ho_so": "Số hồ sơ",
            column: "Danh mục"
        }
    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(fig)
    st.dataframe(data, hide_index=True)

# 4. Giao dien phan tich nhu cau
def show_nhu_cau():

    st.title("Phân tích nhu cầu lao động IT")

    page = st.selectbox(
        "Nội dung phân tích",
        [
            "Tổng quan",
            "Nhóm nghề và chức danh",
            "Xu hướng theo thời gian",
            "Khu vực và doanh nghiệp",
            "Phân tích đa chiều"
        ],
        key="nc_page"
    )

    # 4.1. Thong ke tong quan
    if page == "Tổng quan":

        st.caption("Phạm vi: Toàn bộ dữ liệu")

        overview = load_data(
            "thong_ke_tong_quan"
        ).iloc[0]

        groups = load_data("nhu_cau_nhom_nghe")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Số bản ghi",
            f"{int(overview['so_ban_ghi']):,}"
        )

        c2.metric(
            "Số hồ sơ",
            f"{int(overview['so_ho_so']):,}"
        )

        c3.metric("Số nhóm nghề", len(groups))

        c4, c5, c6 = st.columns(3)

        c4.metric(
            "Số chức danh",
            f"{int(overview['so_chuc_danh']):,}"
        )

        c5.metric(
            "Số tên doanh nghiệp",
            f"{int(overview['so_ten_doanh_nghiep']):,}"
        )

        c6.metric(
            "Số mã bang/khu vực",
            int(overview["so_ma_bang"])
        )

        show_top(
            groups, "job_group", 10,
            "Nhu cầu theo nhóm nghề"
        )

    # 4.2. Nhom nghe va chuc danh
    elif page == "Nhóm nghề và chức danh":

        st.caption("Phạm vi: Toàn bộ dữ liệu")

        options = {
            "Nhóm nghề": (
                "nhu_cau_nhom_nghe", "job_group"
            ),
            "Chức danh": (
                "nhu_cau_chuc_danh", "JOB_TITLE"
            ),
            "Tên nghề SOC": (
                "nhu_cau_soc", "SOC_TITLE"
            )
        }

        choice = st.radio(
            "Thống kê theo",
            list(options),
            horizontal=True,
            key="nc_job_type"
        )

        name, column = options[choice]
        df = load_data(name)

        keyword = st.text_input(
            "Tìm kiếm",
            key="nc_keyword"
        )

        df = df[
            df[column].str.contains(
                keyword,
                case=False,
                na=False,
                regex=False
            )
        ]

        top_n = st.slider(
            "Số lượng hiển thị",
            5, 30, 10,
            key="nc_job_top"
        )

        show_top(df, column, top_n, choice)

    # 4.3. Xu huong theo thoi gian
    elif page == "Xu hướng theo thời gian":

        st.caption("Cùng kỳ tháng 1–9, 2020–2024")

        yearly = load_data(
            "xu_huong_theo_nam"
        ).sort_values("received_year")

        groups = load_data("xu_huong_nhom_nghe")

        fig = px.line(
            yearly,
            x="received_year",
            y="so_ho_so",
            markers=True,
            title="Xu hướng tổng số hồ sơ"
        )

        st.plotly_chart(fig)
        st.dataframe(yearly, hide_index=True)

        selected = st.multiselect(
            "Chọn nhóm nghề",
            sorted(groups["job_group"].unique()),
            default=["Software Development", "Data & AI"],
            key="nc_trend_groups"
        )

        df = groups[
            groups["job_group"].isin(selected)
        ].sort_values("received_year")

        fig = px.line(
            df,
            x="received_year",
            y="so_ho_so",
            color="job_group",
            markers=True,
            title="Xu hướng theo nhóm nghề"
        )

        st.plotly_chart(fig)

        fig = px.bar(
            df,
            x="received_year",
            y="tang_truong_pct",
            color="job_group",
            barmode="group",
            title="Tăng trưởng cùng kỳ (%)"
        )

        st.plotly_chart(fig)
        st.dataframe(df, hide_index=True)

    # 4.4. Khu vuc va doanh nghiep
    elif page == "Khu vực và doanh nghiệp":

        st.caption("Cùng kỳ tháng 1–9, 2020–2024")

        options = {
            "Bang": (
                "nhu_cau_theo_bang", "WORKSITE_STATE"
            ),
            "Thành phố": (
                "nhu_cau_theo_thanh_pho", "WORKSITE_CITY"
            ),
            "Doanh nghiệp": (
                "nhu_cau_theo_doanh_nghiep", "EMPLOYER_NAME"
            )
        }

        choice = st.radio(
            "Thống kê theo",
            list(options),
            horizontal=True,
            key="nc_region_type"
        )

        name, column = options[choice]
        df = load_data(name)

        if choice == "Thành phố":

            state = st.selectbox(
                "Chọn bang",
                sorted(df["WORKSITE_STATE"].unique()),
                key="nc_city_state"
            )

            df = df[df["WORKSITE_STATE"] == state]

        top_n = st.slider(
            "Số lượng hiển thị",
            5, 30, 10,
            key="nc_region_top"
        )

        show_top(df, column, top_n, choice)

    # 4.5. Phan tich da chieu
    elif page == "Phân tích đa chiều":

        st.caption("Cùng kỳ tháng 1–9, 2020–2024")

        df = load_data("nhu_cau_da_chieu")
        pivot = load_data("nhu_cau_pivot")

        c1, c2, c3 = st.columns(3)

        with c1:
            states = st.multiselect(
                "Bang",
                sorted(df["WORKSITE_STATE"].unique()),
                default=["CA", "TX"],
                key="nc_multi_states"
            )

        with c2:
            groups = st.multiselect(
                "Nhóm nghề",
                sorted(df["job_group"].unique()),
                default=["Data & AI"],
                key="nc_multi_groups"
            )

        with c3:
            years = st.multiselect(
                "Năm",
                sorted(df["received_year"].unique()),
                default=[2020, 2021, 2022, 2023, 2024],
                key="nc_multi_years"
            )

        filtered = df[
            df["WORKSITE_STATE"].isin(states) &
            df["job_group"].isin(groups) &
            df["received_year"].isin(years)
        ].sort_values("received_year")

        if filtered.empty:
            st.warning("Không có dữ liệu phù hợp.")
        else:
            fig = px.line(
                filtered,
                x="received_year",
                y="so_ho_so",
                color="WORKSITE_STATE",
                line_dash="job_group",
                markers=True,
                title="So sánh nhu cầu lao động IT"
            )

            st.plotly_chart(fig)
            st.dataframe(filtered, hide_index=True)

        st.subheader("Bảng Pivot")

        filtered_pivot = pivot[
            pivot["WORKSITE_STATE"].isin(states) &
            pivot["job_group"].isin(groups)
        ]

        columns = [
            "WORKSITE_STATE", "job_group"
        ] + [str(y) for y in sorted(years)]

        st.dataframe(
            filtered_pivot[columns],
            hide_index=True
        )

        st.caption(
            "Một hồ sơ có thể xuất hiện tại nhiều khu vực. "
            "Không cộng trực tiếp để suy ra tổng hồ sơ phân biệt."
        )

    # 5. Ghi chu nguon du lieu
    st.divider()

    st.caption(
        "Nguồn: H-1B LCA. Số hồ sơ là chỉ báo nhu cầu "
        "lao động, không phải số người thực tế được tuyển."
    )
