import streamlit as st
from services.nhu_cau_service import get_validation

st.set_page_config(
    page_title="Kiểm định dữ liệu",
    page_icon="🛡️",
    layout="wide"
)

from dashboard.ui import apply_style
apply_style()


st.title("🛡️ Kiểm định kết quả phân tích")

st.caption(
    "Kiểm định các bảng kết quả phân tích nhu cầu lao động IT."
)

df = get_validation()

total = len(df)
passed = int((df["trang_thai"] == "DAT").sum())
failed = total - passed

c1, c2, c3 = st.columns(3)

c1.metric("Tổng phép kiểm định", total)
c2.metric("Đạt", passed)
c3.metric("Không đạt", failed)

if total > 0 and failed == 0:
    st.success("Tất cả phép kiểm định đều đạt.")
else:
    st.warning("Cần kiểm tra lại kết quả.")

st.divider()

status = st.selectbox(
    "Trạng thái",
    ["Tất cả", "DAT", "KHONG DAT"]
)

if status != "Tất cả":
    df = df[df["trang_thai"] == status]

st.dataframe(df, hide_index=True)

st.download_button(
    "Tải báo cáo kiểm định",
    data=df.to_csv(index=False).encode("utf-8-sig"),
    file_name="bao_cao_kiem_dinh.csv",
    mime="text/csv"
)

st.caption(
    "Kết quả chỉ phản ánh phạm vi các tiêu chí đã kiểm định."
)
