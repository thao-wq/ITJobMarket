
import streamlit as st
import plotly.express as px
import pandas as pd

from services.nhu_cau_service import (
    get_job_groups, lookup_job
)

from dashboard.ui import (
    page_header, job_label, state_label,
    format_number, format_percent,
    display_table, demand_note
)


# 1. Hien thi bang xep hang
def show_ranking(df, column, title, period):

    st.subheader(title)
    st.caption(f"Phạm vi: {period}")

    if df.empty:
        st.info("Không có dữ liệu phù hợp.")
        return

    data = df.copy()

    if column == "WORKSITE_STATE":
        data[column] = data[column].map(state_label)

    labels = {
        "JOB_TITLE": "Chức danh",
        "EMPLOYER_NAME": "Doanh nghiệp",
        "city_state": "Thành phố",
        "WORKSITE_STATE": "Bang/khu vực"
    }

    fig = px.bar(
        data,
        x="so_ho_so", y=column,
        orientation="h",
        text=data["so_ho_so"].map(format_number),
        labels={
            "so_ho_so": "Số hồ sơ H-1B LCA",
            column: labels[column]
        },
        color_discrete_sequence=["#2563EB"]
    )

    fig.update_traces(
        textposition="outside",
        cliponaxis=False
    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        yaxis_title=None,
        separators=",.",
        height=max(350, len(data) * 40 + 100),
        margin=dict(l=10, r=60, t=20, b=20)
    )

    st.plotly_chart(fig)

    with st.expander("Xem bảng số liệu chi tiết"):
        display_table(df)

        st.download_button(
            "Tải kết quả CSV",
            data=df.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"{column}.csv",
            mime="text/csv",
            key=f"tc_download_{column}"
        )


# 2. Giao dien tra cuu
def show_tra_cuu():

    page_header(
        "Tra cứu nghề nghiệp IT",
        "Tìm hiểu nhu cầu, xu hướng, chức danh, "
        "doanh nghiệp và khu vực làm việc "
        "của nhóm nghề bạn quan tâm.",
        "Tháng 1–9 hằng năm, giai đoạn 2020–2024"
    )

    demand_note()

    with st.form("tc_form"):

        job = st.selectbox(
            "Nhóm nghề muốn tìm hiểu",
            get_job_groups(),
            format_func=job_label
        )

        top_n = st.radio(
            "Số kết quả trong mỗi bảng xếp hạng",
            [5, 10, 15, 20],
            format_func=lambda n: f"Top {n}",
            horizontal=True
        )

        st.caption(
            "Áp dụng cho chức danh, doanh nghiệp, "
            "thành phố và bang/khu vực."
        )

        submitted = st.form_submit_button(
            "Tra cứu thông tin",
            type="primary"
        )

    if submitted:
        st.session_state["tc_result"] = lookup_job(job, top_n)

    if "tc_result" not in st.session_state:
        st.info("Chọn nhóm nghề và nhấn Tra cứu thông tin.")
        return

    result = st.session_state["tc_result"]

    year = result["year"]
    group = job_label(result["job_group"])
    total = result["so_ho_so"]
    growth = result["tang_truong_pct"]

    # 3. Ket qua tong quan
    st.header(f"Kết quả: {group}")

    c1, c2 = st.columns(2)

    with c1:
        st.metric(
            "Số hồ sơ H-1B LCA",
            format_number(total)
        )
        st.caption(f"Tháng 1–9/{year}")

    with c2:
        st.metric(
            "Tăng trưởng số hồ sơ",
            format_percent(growth)
        )
        st.caption(f"So với tháng 1–9/{year - 1}")

    if pd.notna(growth):

        if growth > 0:
            status = f"tăng {format_percent(growth)}"
        elif growth < 0:
            status = f"giảm {format_percent(abs(growth))}"
        else:
            status = "không thay đổi"

        st.write(
            f"**Nhận xét:** Nhóm nghề này ghi nhận "
            f"{format_number(total)} hồ sơ trong "
            f"9 tháng đầu năm {year}, {status} "
            "so với cùng kỳ năm trước."
        )

    st.divider()

    # 4. Xu huong theo nam
    st.subheader("1. Xu hướng nhu cầu qua các năm")

    st.caption(
        "So sánh số hồ sơ trong cùng kỳ 9 tháng đầu năm."
    )

    fig = px.line(
        result["trend"],
        x="received_year", y="so_ho_so",
        markers=True,
        labels={
            "received_year": "Năm",
            "so_ho_so": "Số hồ sơ H-1B LCA"
        },
        color_discrete_sequence=["#2563EB"]
    )

    fig.update_xaxes(dtick=1, tickformat="d")
    fig.update_layout(separators=",.")

    st.plotly_chart(fig)

    with st.expander("Xem số liệu theo năm"):
        display_table(result["trend"])

    # 5. Tra cuu chi tiet
    st.subheader("2. Thông tin nghề nghiệp chi tiết")

    st.write(
        "Chọn danh mục để xem các đối tượng "
        "có số hồ sơ cao trong nhóm nghề này."
    )

    tabs = st.tabs([
        "Chức danh", "Doanh nghiệp",
        "Thành phố", "Bang/khu vực"
    ])

    period = "Tháng 1–9 hằng năm, 2020–2024"

    with tabs[0]:
        show_ranking(
            result["jobs"], "JOB_TITLE",
            "Chức danh có nhiều hồ sơ nhất", period
        )

    with tabs[1]:
        show_ranking(
            result["companies"], "EMPLOYER_NAME",
            "Doanh nghiệp có nhiều hồ sơ nhất", period
        )

    with tabs[2]:
        cities = result["cities"].copy()

        cities["city_state"] = (
            cities["WORKSITE_CITY"] + ", " +
            cities["WORKSITE_STATE"].map(state_label)
        )

        show_ranking(
            cities, "city_state",
            "Thành phố có nhiều hồ sơ nhất", period
        )

    with tabs[3]:
        show_ranking(
            result["states"], "WORKSITE_STATE",
            "Bang/khu vực có nhiều hồ sơ nhất",
            f"Tháng 1–9/{year}"
        )

    st.divider()
    demand_note()
