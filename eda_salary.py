import os
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["PATH"] += os.pathsep + r"C:\hadoop\bin"

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder \
    .appName("EDA_H1B_Salary") \
    .config("spark.driver.memory", "6g") \
    .config("spark.local.dir", "E:/spark_temp") \
    .getOrCreate()

df = spark.read.parquet("data/processed/h1b_it_clean.parquet")
df.cache()

total_rows = df.count()
print(f"\nTỔNG QUAN TẬP LƯƠNG IT SẠCH: {total_rows:,} BẢN GHI\n")

os.makedirs("reports/eda", exist_ok=True)

print(" THỐNG KÊ MÔ TẢ TỔNG QUAN (USD/NĂM):")
df_overview = df.select(
    F.count("annual_salary").alias("tong_so_luong"),
    F.round(F.min("annual_salary"), 0).alias("min"),
    F.round(F.percentile_approx("annual_salary", 0.25), 0).alias("Q1_25%"),
    F.round(F.percentile_approx("annual_salary", 0.50), 0).alias("trung_vi_Median"),
    F.round(F.avg("annual_salary"), 0).alias("trung_binh_Mean"),
    F.round(F.percentile_approx("annual_salary", 0.75), 0).alias("Q3_75%"),
    F.round(F.max("annual_salary"), 0).alias("max"),
    F.round(F.stddev("annual_salary"), 0).alias("do_lech_chuan_Std"),
    F.round(F.skewness("annual_salary"), 2).alias("do_lech_Skewness")
)
df_overview.show(truncate=False)
df_overview.toPandas().to_csv("reports/eda/1_tong_quan_luong.csv", index=False, encoding="utf-8-sig")


print("2. PHÂN BỐ LƯƠNG THEO KHOẢNG:")
df_dist = df.withColumn(
    "khoang_luong",
    F.when(F.col("annual_salary") < 60000, "1. 15,000$ - 59,999$")
     .when(F.col("annual_salary") < 100000, "2. 60,000$ - 99,999$")
     .when(F.col("annual_salary") < 140000, "3. 100,000$ - 139,999$")
     .when(F.col("annual_salary") < 180000, "4. 140,000$ - 179,999$")
     .otherwise("5. Từ 180,000$ trở lên")
).groupBy("khoang_luong").agg(
    F.count("*").alias("so_luong"),
    F.round(F.count("*") * 100.0 / total_rows, 2).alias("ty_le_%")
).orderBy("khoang_luong")

df_dist.show(truncate=False)
df_dist.toPandas().to_csv("reports/eda/2_phan_bo_khoang_luong.csv", index=False, encoding="utf-8-sig")

print("3. LƯƠNG TRUNG BÌNH & TRUNG VỊ THEO CẤP BẬC (job_level):")
df_level = df.groupBy("job_level").agg(
    F.count("*").alias("so_luong"),
    F.round(F.count("*") * 100.0 / total_rows, 2).alias("ty_le_%"),
    F.round(F.avg("annual_salary"), 0).alias("luong_trung_binh"),
    F.round(F.percentile_approx("annual_salary", 0.50), 0).alias("luong_trung_vi"),
    F.round(F.percentile_approx("annual_salary", 0.25), 0).alias("Q1"),
    F.round(F.percentile_approx("annual_salary", 0.75), 0).alias("Q3")
).orderBy(F.desc("luong_trung_vi"))

df_level.show(truncate=False)
df_level.toPandas().to_csv("reports/eda/3_luong_theo_cap_bac.csv", index=False, encoding="utf-8-sig")

print("4. LƯƠNG THEO NHÓM NGÀNH IT (job_category):")
df_cat = df.withColumn("job_category", F.initcap(F.col("job_category"))) \
    .groupBy("job_category").agg(
        F.count("*").alias("so_luong"),
        F.round(F.count("*") * 100.0 / total_rows, 2).alias("ty_le_%"),
        F.round(F.avg("annual_salary"), 0).alias("luong_trung_binh"),
        F.round(F.percentile_approx("annual_salary", 0.50), 0).alias("luong_trung_vi")
    ).orderBy(F.desc("so_luong"))

print("Tổng số nhóm ngành:", df_cat.count())
df_cat.toPandas().to_csv("reports/eda/4_luong_theo_nhom_nganh.csv", index=False, encoding="utf-8-sig")

df.unpersist()
spark.stop()