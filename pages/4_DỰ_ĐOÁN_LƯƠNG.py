import os
import sys

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["PATH"] += os.pathsep + r"C:\hadoop\bin"

import streamlit as st
import pandas as pd
import plotly.express as px
from pyspark.sql import SparkSession
from pyspark.ml import PipelineModel

st.set_page_config(page_title="Dự đoán lương ML", page_icon="🤖", layout="wide")

from dashboard.ui import apply_style
apply_style()

st.title("🤖 Dự đoán Mức lương IT (Linear Regression - Spark MLlib)")
st.caption("Nhập thông tin vị trí công việc để mô hình ước tính mức lương năm và so sánh chênh lệch giữa các cấp bậc.")

@st.cache_resource
def load_spark_and_model():
    spark = SparkSession.builder \
        .appName("StreamlitSalaryPredict") \
        .master("local[1]") \
        .config("spark.driver.host", "127.0.0.1") \
        .config("spark.driver.bindAddress", "127.0.0.1") \
        .getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    model = PipelineModel.load("models/salary_lr_model")
    return spark, model

# Đọc và hiển thị metrics
metrics_path = "reports/ml/metrics.csv"
mae_value = 0.0
if os.path.exists(metrics_path):
    df_metrics = pd.read_csv(metrics_path)
    mae_row = df_metrics[df_metrics["metric"] == "MAE"]
    if not mae_row.empty:
        mae_value = float(mae_row.iloc[0]["value"])

    with st.container(border=True):
        st.markdown("#### Độ chính xác của mô hình trên tập kiểm thử")
        cols = st.columns(len(df_metrics))
        for col, (_, row) in zip(cols, df_metrics.iterrows()):
            val = f"{row['value']:.4f}" if row["metric"] == "R2" else f"${row['value']:,.0f}"
            col.metric(row["metric"], val)

st.write("")

# Form nhập liệu trong khung gọn gàng
with st.container(border=True):
    st.markdown("#### 1. Nhập thông tin công việc")
    c1, c2, c3 = st.columns(3)

    with c1:
        year = st.selectbox("Năm dự đoán", [2024, 2025, 2026], index=0)
        job_level = st.selectbox("Cấp bậc (job_level)", ["Entry/Junior", "Mid-Level", "Senior"], index=1)

    with c2:
        common_cats = [
            "Software Developers",
            "Software Developers, Applications",
            "Computer Systems Analysts",
            "Data Scientists",
            "Computer and Information Research Scientists",
            "Information Security Analysts",
            "Database Administrators",
            "Network and Computer Systems Administrators",
            "Khác (Tự nhập)"
        ]
        selected_cat = st.selectbox("Nhóm ngành (job_category)", common_cats)
        job_category = st.text_input("Nhập nhóm ngành tùy chỉnh", "Software Developers") if selected_cat == "Khác (Tự nhập)" else selected_cat

        common_states = ["CA", "WA", "NY", "TX", "MA", "IL", "NJ", "VA", "GA", "NC", "FL", "CO", "PA", "OH", "MI"]
        state = st.selectbox("Bang làm việc", common_states, index=0)

    with c3:
        st.write("**Kỹ năng / Vị trí đặc thù:**")
        is_ai_ml = 1.0 if st.checkbox("AI / Machine Learning") else 0.0
        is_data = 1.0 if st.checkbox("Data / Big Data") else 0.0
        is_cloud = 1.0 if st.checkbox("Cloud / DevOps") else 0.0
        is_security = 1.0 if st.checkbox("Security / Cyber") else 0.0
        is_lead = 1.0 if st.checkbox("Lead / Architect / Manager") else 0.0

    predict_btn = st.button("🔮 Dự đoán mức lương", type="primary", use_container_width=True)

if predict_btn:
    if not os.path.exists("models/salary_lr_model"):
        st.error("Chưa tìm thấy thư mục models/salary_lr_model. Hãy chạy train_salary_model.py trước!")
    else:
        with st.spinner("Đang chạy mô hình dự đoán cho 3 cấp bậc..."):
            spark, model = load_spark_and_model()
            safe_cat = job_category.replace("'", "''")
            safe_state = state.strip().upper().replace("'", "''")

            # Dự đoán cùng lúc cả 3 cấp bậc bằng 1 câu Spark SQL duy nhất -> rất nhanh & không lỗi worker
            levels = ["Entry/Junior", "Mid-Level", "Senior"]
            sql_parts = [
                f"""SELECT
                    CAST({int(year)} AS INT) AS year,
                    '{lvl}' AS job_level,
                    '{safe_cat}' AS job_category,
                    '{safe_state}' AS state,
                    CAST({float(is_ai_ml)} AS DOUBLE) AS is_ai_ml,
                    CAST({float(is_data)} AS DOUBLE) AS is_data,
                    CAST({float(is_cloud)} AS DOUBLE) AS is_cloud,
                    CAST({float(is_security)} AS DOUBLE) AS is_security,
                    CAST({float(is_lead)} AS DOUBLE) AS is_lead"""
                for lvl in levels
            ]
            input_df = spark.sql(" UNION ALL ".join(sql_parts))
            preds = {r["job_level"]: float(r["prediction"]) for r in model.transform(input_df).select("job_level", "prediction").collect()}

        pred_selected = preds[job_level]
        low_est = max(0.0, pred_selected - mae_value)
        high_est = pred_selected + mae_value

        st.write("")
        with st.container(border=True):
            st.markdown("#### 2. Kết quả ước tính")
            r1, r2, r3 = st.columns(3)
            r1.metric("Mức lương dự đoán", f"${pred_selected:,.0f} / năm")
            r2.metric("Khoảng thấp (ước tính - MAE)", f"${low_est:,.0f} / năm")
            r3.metric("Khoảng cao (ước tính + MAE)", f"${high_est:,.0f} / năm")

            df_chart = pd.DataFrame({
                "Cấp bậc": levels,
                "Lương dự đoán (USD)": [preds[l] for l in levels],
                "Trạng thái": ["Đang chọn" if l == job_level else "So sánh" for l in levels]
            })
            fig = px.bar(
                df_chart,
                x="Cấp bậc",
                y="Lương dự đoán (USD)",
                color="Trạng thái",
                text_auto="$,.0f",
                title=f"So sánh lương theo cấp bậc — {job_category} ({state}, {year})",
                color_discrete_map={"Đang chọn": "#2563EB", "So sánh": "#CBD5E1"}
            )
            fig.update_layout(height=380, showlegend=False, plot_bgcolor="white")
            st.plotly_chart(fig, use_container_width=True)