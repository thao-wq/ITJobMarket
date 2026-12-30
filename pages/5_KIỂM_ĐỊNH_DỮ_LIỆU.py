
import streamlit as st

from services.nhu_cau_service import get_validation

from dashboard.ui import (
    apply_style, page_header, display_table,
    format_percent
)

st.set_page_config(
    page_title="Kiểm định dữ liệu",
    page_icon="🛡️",
    layout="wide"
)

apply_style()

# 1. Gioi thieu
page_header(
    "Kiểm định chất lượng dữ liệu",
    "Kiểm tra cấu trúc, miền giá trị và tính nhất quán "
    "của các bảng kết quả phân tích nhu cầu lao động IT."
)

# 2. Doc ket qua kiem dinh
df = get_validation()

total = len(df)
passed = int((df["trang_thai"] == "DAT").sum())
failed = total - passed

rate = passed / total * 100 if total > 0 else 0

# 3. Thong ke ket qua
st.subheader("Tổng quan kết quả kiểm định")

c1, c2, c3 = st.columns(3)

c1.metric("Tiêu chí kiểm định", total)
c2.metric("Đạt yêu cầu", passed)
c3.metric("Không đạt yêu cầu", failed)

st.write(f"**Tỷ lệ tiêu chí đạt: {format_percent(rate)}**")
st.progress(rate / 100)

if total == 0:
    st.warning("Chưa có kết quả kiểm định.")
elif failed == 0:
    st.success(f"Tất cả {total} tiêu chí kiểm định đều đạt.")
else:
    st.warning(f"Có {failed} tiêu chí cần kiểm tra lại.")

st.caption(
    "Kết quả chỉ phản ánh phạm vi các tiêu chí "
    "đã xây dựng, không khẳng định dữ liệu "
    "chính xác tuyệt đối."
)

st.divider()

# 4. Ket qua chi tiet
st.subheader("Kết quả kiểm định chi tiết")

options = {
    "Tất cả tiêu chí": None,
    "Đạt yêu cầu": "DAT",
    "Không đạt yêu cầu": "KHONG DAT"
}

status = st.selectbox(
    "Lọc theo trạng thái kiểm định",
    list(options)
)

if options[status] is not None:
    df = df[df["trang_thai"] == options[status]]

st.caption(f"Đang hiển thị {len(df)} tiêu chí.")

if df.empty:
    st.info("Không có tiêu chí thuộc trạng thái đã chọn.")
else:
    data = df.copy()

    data["trang_thai"] = data["trang_thai"].replace({
        "DAT": "Đạt",
        "KHONG DAT": "Không đạt"
    })

    display_table(data)

# 5. Tai bao cao
st.download_button(
    "Tải kết quả kiểm định CSV",
    data=df.to_csv(index=False).encode("utf-8-sig"),
    file_name="bao_cao_kiem_dinh.csv",
    mime="text/csv"
)
