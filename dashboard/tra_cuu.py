import streamlit as st
import plotly.express as px

from services.nhu_cau_service import (
    get_job_groups,
    lookup_job
)


# 1. Hien thi bang xep hang
def show_ranking(df, column, title):

    st.subheader(title)

    if df.empty:
        st.info("Không có dữ liệu phù hợp.")
        return

    fig = px.bar(
        df,
        x="so_ho_so",
        y=column,
        orientation="h",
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

    st.dataframe(df, hide_index=True)

    st.download_button(
        "Tải kết quả CSV",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"{column}.csv",
        mime="text/csv",
        key=f"tc_download_{column}"
    )


# 2. Chuc nang tra cuu nghe nghiep
def show_tra_cuu():

    st.title("Tra cứu nghề nghiệp")

    st.write(
        "Tìm hiểu nhu cầu, xu hướng, chức danh, "
        "doanh nghiệp và khu vực của nghề bạn quan tâm."
    )

    # Tiep nhan yeu cau
    with st.form("tc_form"):

        job = st.selectbox(
            "Nhóm nghề quan tâm",
            get_job_groups()
        )

        top_n = st.slider(
            "Số lượng kết quả xếp hạng",
            5, 20, 5
        )

        submitted = st.form_submit_button(
            "Tra cứu nghề nghiệp",
            type="primary"
        )

    # Xu ly yeu cau
    if submitted:
        st.session_state["tc_result"] = lookup_job(
            job, top_n
        )

    if "tc_result" not in st.session_state:
        st.info("Chọn nhóm nghề để bắt đầu tra cứu.")
        return

    result = st.session_state["tc_result"]

    st.divider()
    st.header(result["job_group"])

    st.caption(
        "Nguồn: H-1B LCA. "
        "Phạm vi: tháng 1–9, giai đoạn 2020–2024."
    )

    # 3. Chi so tong quan
    c1, c2 = st.columns(2)

    c1.metric(
        f"Số hồ sơ cùng kỳ {result['year']}",
        f"{result['so_ho_so']:,}"
    )

    growth = result["tang_truong_pct"]

    if growth == growth:
        c2.metric(
            "Tăng trưởng so với cùng kỳ năm trước",
            f"{growth:.2f}%"
        )
    else:
        c2.metric("Tăng trưởng", "Không có dữ liệu")

    # 4. Xu huong nghe nghiep
    st.subheader("Xu hướng nhu cầu lao động")

    fig = px.line(
        result["trend"],
        x="received_year",
        y="so_ho_so",
        markers=True,
        labels={
            "received_year": "Năm",
            "so_ho_so": "Số hồ sơ"
        }
    )

    fig.update_xaxes(dtick=1)

    st.plotly_chart(fig)

    st.dataframe(
        result["trend"],
        hide_index=True
    )

    # 5. Nhan xet tu dong
    if growth == growth:

        if growth > 0:
            status = f"tăng {growth:.2f}%"
        elif growth < 0:
            status = f"giảm {abs(growth):.2f}%"
        else:
            status = "không thay đổi"

        st.info(
            f"Nhóm {result['job_group']} có "
            f"{result['so_ho_so']:,} hồ sơ "
            f"trong cùng kỳ năm {result['year']}, "
            f"{status} so với cùng kỳ năm trước."
        )

    # 6. Thong tin chi tiet
    tabs = st.tabs([
        "Chức danh",
        "Doanh nghiệp",
        "Thành phố",
        "Bang"
    ])

    with tabs[0]:
        st.caption("Cùng kỳ tháng 1–9, 2020–2024")

        show_ranking(
            result["jobs"],
            "JOB_TITLE",
            "Chức danh nổi bật"
        )

    with tabs[1]:
        st.caption("Cùng kỳ tháng 1–9, 2020–2024")

        show_ranking(
            result["companies"],
            "EMPLOYER_NAME",
            "Doanh nghiệp nổi bật"
        )

    with tabs[2]:
        st.caption("Cùng kỳ tháng 1–9, 2020–2024")

        cities = result["cities"].copy()

        cities["city_state"] = (
            cities["WORKSITE_CITY"] + ", " +
            cities["WORKSITE_STATE"]
        )

        show_ranking(
            cities,
            "city_state",
            "Thành phố nổi bật"
        )

    with tabs[3]:
        st.caption(
            f"Tháng 1–9/{result['year']}"
        )

        show_ranking(
            result["states"],
            "WORKSITE_STATE",
            "Bang nổi bật"
        )

    st.divider()

    st.caption(
        "Số hồ sơ là chỉ báo nhu cầu lao động, "
        "không phải số vị trí đang tuyển dụng thực tế."
    )