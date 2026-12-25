import os
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["PATH"] += os.pathsep + r"C:\hadoop\bin"

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.window import Window

spark = SparkSession.builder \
    .appName("EDA_Salary_Trend_2020_2024") \
    .config("spark.driver.memory", "6g") \
    .config("spark.local.dir", "E:/spark_temp") \
    .getOrCreate()

df = spark.read.parquet("data/processed/h1b_it_clean.parquet")
df.cache()
os.makedirs("reports/eda", exist_ok=True)

# -------------------------------------------------------------------------
# PHẦN 1: BIẾN ĐỘNG LƯƠNG CHUNG QUA CÁC NĂM (2020 - 2024) & TỐC ĐỘ TĂNG TRƯỞNG
# -------------------------------------------------------------------------
print("1. BIẾN ĐỘNG LƯƠNG NGÀNH IT QUA CÁC NĂM (2020 - 2024):")
w_year = Window.orderBy("year")

df_year = df.groupBy("year").agg(
    F.count("*").alias("so_ho_so"),
    F.round(F.avg("annual_salary"), 0).alias("luong_trung_binh"),
    F.round(F.percentile_approx("annual_salary", 0.50), 0).alias("luong_trung_vi"),
    F.round(F.percentile_approx("annual_salary", 0.25), 0).alias("Q1"),
    F.round(F.percentile_approx("annual_salary", 0.75), 0).alias("Q3")
).withColumn(
    "trung_vi_nam_truoc", F.lag("luong_trung_vi").over(w_year)
).withColumn(
    "tang_truong_trung_vi_%",
    F.round((F.col("luong_trung_vi") - F.col("trung_vi_nam_truoc")) * 100.0 / F.col("trung_vi_nam_truoc"), 2)
).drop("trung_vi_nam_truoc").orderBy("year")

df_year.show(truncate=False)
df_year.toPandas().to_csv("reports/eda/5_bien_dong_luong_theo_nam.csv", index=False, encoding="utf-8-sig")

# -------------------------------------------------------------------------
# PHẦN 2: BIẾN ĐỘNG LƯƠNG THEO NĂM & CẤP BẬC (job_level)
# -------------------------------------------------------------------------
print("2. BIẾN ĐỘNG LƯƠNG THEO NĂM VÀ CẤP BẬC:")
df_level_year = df.groupBy("year", "job_level").agg(
    F.count("*").alias("so_ho_so"),
    F.round(F.avg("annual_salary"), 0).alias("luong_trung_binh"),
    F.round(F.percentile_approx("annual_salary", 0.50), 0).alias("luong_trung_vi")
).orderBy("year", "job_level")

df_level_year.show(15, truncate=False)
df_level_year.toPandas().to_csv("reports/eda/6_bien_dong_luong_cap_bac_nam.csv", index=False, encoding="utf-8-sig")

df.unpersist()
spark.stop()