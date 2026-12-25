import os
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["PATH"] += os.pathsep + r"C:\hadoop\bin"

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder \
    .appName("Process_H1B_IT_Only") \
    .config("spark.driver.memory", "6g") \
    .config("spark.local.dir", "E:/spark_temp") \
    .getOrCreate()

# 1. Đọc toàn bộ file CSV H-1B gốc (2020 - 2024)
print("1. Đang đọc dữ liệu H-1B gốc...")
df_raw = spark.read.csv(
    "data/raw/h1b/*.csv",
    header=True,
    inferSchema=False,
    escape='"'
)
raw_count = df_raw.count()
print(f"   -> Tổng số dòng H-1B gốc: {raw_count:,}")

# 2. Lọc hồ sơ đạt chuẩn ngành CNTT (Certified + SOC 15- + Full-time)
print("2. Đang lọc dữ liệu ngành CNTT...")
df_it = df_raw.filter(
    (F.col("CASE_STATUS") == "Certified") &
    (F.col("SOC_CODE").startswith("15-")) &
    (F.col("FULL_TIME_POSITION") == "Y")
)
it_count = df_it.count()
print(f"   -> Số dòng sau khi lọc ngành IT: {it_count:,}")

# 3. Dùng Regex làm sạch số lương và quy đổi toàn bộ về USD/năm
print("3. Đang tách lương và quy đổi về USD/năm...")
wage_clean = F.regexp_replace(F.col("WAGE_RATE_OF_PAY_FROM"), r"[^0-9.]", "").cast("double")

df_clean = df_it.withColumn(
    "annual_salary",
    F.when(F.col("WAGE_UNIT_OF_PAY") == "Year", wage_clean)
     .when(F.col("WAGE_UNIT_OF_PAY") == "Month", wage_clean * 12)
     .when(F.col("WAGE_UNIT_OF_PAY") == "Bi-Weekly", wage_clean * 26)
     .when(F.col("WAGE_UNIT_OF_PAY") == "Week", wage_clean * 52)
     .when(F.col("WAGE_UNIT_OF_PAY") == "Hour", wage_clean * 2080)
     .otherwise(None)
)

# 4. Chuẩn hóa 4 bậc lương gốc sang 3 cấp bậc (job_level)
df_clean = df_clean.withColumn(
    "job_level",
    F.when(F.col("PW_WAGE_LEVEL") == "Level I", "Entry/Junior")
     .when(F.col("PW_WAGE_LEVEL") == "Level II", "Mid-Level")
     .when(F.col("PW_WAGE_LEVEL").isin("Level III", "Level IV"), "Senior")
     .otherwise("Mid-Level")
)

# 5. Chọn 7 cột cốt lõi phục vụ EDA và Machine Learning
df_selected = df_clean.select(
    F.trim(F.col("JOB_TITLE")).alias("job_title"),
    F.trim(F.col("SOC_TITLE")).alias("job_category"),
    F.trim(F.col("EMPLOYER_NAME")).alias("company"),
    F.trim(F.col("WORKSITE_CITY")).alias("city"),
    F.trim(F.col("WORKSITE_STATE")).alias("state"),
    F.col("job_level"),
    F.col("annual_salary")
)

# 6. Xóa các dòng Null hoặc lương <= 0
df_selected = df_selected.dropna(subset=["job_title", "job_category", "state", "annual_salary"]) \
                         .filter(F.col("annual_salary") > 0)

# 7. Lọc ngoại lai 3-Sigma trực tiếp bằng PySpark
print("4. Đang tính toán và lọc ngoại lai 3-Sigma...")
stats = df_selected.agg(
    F.avg("annual_salary").alias("mean_sal"),
    F.stddev("annual_salary").alias("std_sal")
).collect()[0]

mean_sal, std_sal = stats["mean_sal"], stats["std_sal"]
lower_bound = mean_sal - 3 * std_sal
upper_bound = mean_sal + 3 * std_sal
print(f"   -> Ngưỡng 3-Sigma: [{lower_bound:,.0f} - {upper_bound:,.0f}] USD/năm")

df_final = df_selected.filter(
    (F.col("annual_salary") >= lower_bound) &
    (F.col("annual_salary") <= upper_bound)
)

# 8. Lưu ra file Parquet sạch
output_path = "data/processed/h1b_it_clean.parquet"
print(f"5. Đang lưu dữ liệu sạch ra {output_path}...")
df_final.write.mode("overwrite").parquet(output_path)

final_count = df_final.count()
print(f"=== HOÀN TẤT! Tổng số dòng IT sạch cuối cùng: {final_count:,} ===")

spark.stop()