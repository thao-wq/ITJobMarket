# IT Job Market

Phân tích thị trường tuyển dụng ngành IT và dự đoán
mức lương tại Hoa Kỳ giai đoạn 2020–2024 bằng PySpark.

## Chức năng
- Thống kê tổng quan thị trường lao động IT.
- Phân tích nhu cầu theo nhóm nghề, thời gian và khu vực.
- Tra cứu nghề nghiệp.
- Phân tích mức lương.
- Dự đoán mức lương bằng Linear Regression.
- Kiểm định dữ liệu.

## Công nghệ
Python, PySpark, Spark MLlib, Pandas, Parquet,
Streamlit, Plotly, Matplotlib và Seaborn.

## Cài đặt và chạy ứng dụng

Môi trường đã sử dụng: Python 3.14.4 và Java 21.

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

## Cấu trúc dự án
- app.py: Trang chủ ứng dụng.
- pages/: Các trang chức năng.
- dashboard/: Giao diện phân tích và tra cứu.
- services/: Xử lý nghiệp vụ phân tích nhu cầu.
- src/: Mã nguồn xử lý và phân tích nhu cầu.
- Data/: Dữ liệu kết quả phân tích nhu cầu.
- reports/: Kết quả phân tích lương.
- models/: Mô hình dự đoán lương.
- assets/: Tài nguyên giao diện.

## Lưu ý
Mã nguồn, các bảng kết quả phân tích và mô hình đã huấn luyện được lưu trữ trên GitHub. Ứng dụng khai thác trực tiếp các kết quả đã lưu mà không cần thực hiện lại toàn bộ quy trình xử lý dữ liệu.

Số lượng hồ sơ H-1B LCA là chỉ báo nhu cầu lao động,
không đồng nghĩa với số người thực tế được tuyển dụng.
