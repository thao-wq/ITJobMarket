from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, when, count, countDistinct, round, lit
)

spark = SparkSession.builder \
    .appName("ThongKeNhuCauIT") \
    .master("local[4]") \
    .config("spark.sql.shuffle.partitions", "64") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

# 1. Doc du lieu
df = spark.read.parquet(
    "Data/03_final/h1b_it_analysis.parquet"
)

# 2. Phan nhom nghe
soc = col("SOC_TITLE")
title = col("JOB_TITLE")

df = df.withColumn(
    "job_group",

    when(
        soc.rlike("information security|penetration tester|digital forensics") |
        title.rlike("cybersecurity|information security"),
        "Cybersecurity"
    )

    .when(
        soc.rlike("software quality assurance") |
        title.rlike(r"\b(qa engineer|software tester|qa tester)\b"),
        "Software Testing & QA"
    )

    .when(
        soc.rlike("data scientist|business intelligence|data warehousing") |
        title.rlike(
            "data scientist|data engineer|data analyst|"
            "machine learning|artificial intelligence|"
            "business intelligence"
        ),
        "Data & AI"
    )

    .when(
        soc.rlike("database administrator|database architect"),
        "Database"
    )

    .when(
        soc.rlike("information technology project manager|computer and information systems manager"),
        "IT Management"
    )

    .when(
        soc.rlike("computer hardware engineer") |
        title.rlike("embedded software|embedded engineer"),
        "Hardware & Embedded"
    )

    .when(
        soc.rlike("computer network|network and computer systems|computer user support") |
        title.rlike("devops|cloud engineer|cloud architect"),
        "Network & Infrastructure"
    )

    .when(
        soc.rlike("computer systems analyst|computer systems engineer"),
        "Systems & Architecture"
    )

    .when(
        soc.rlike(
            "software developer|computer programmer|"
            "web developer|web and digital interface|"
            "video game designer"
        ) |
        title.rlike("software engineer|software developer"),
        "Software Development"
    )

    .otherwise("Other IT")
)

df.write.mode("overwrite").parquet(
    "Data/03_final/h1b_it_grouped.parquet"
)

df = spark.read.parquet(
    "Data/03_final/h1b_it_grouped.parquet"
)

# 3. Thong ke tong quan
overview = df.agg(
    count("*").alias("so_ban_ghi"),
    countDistinct("CASE_NUMBER").alias("so_ho_so"),
    countDistinct("JOB_TITLE").alias("so_chuc_danh"),
    countDistinct("SOC_TITLE").alias("so_ten_nghe"),
    countDistinct("EMPLOYER_NAME").alias("so_ten_doanh_nghiep"),
    countDistinct("WORKSITE_STATE").alias("so_ma_bang")
)

total = overview.first()["so_ho_so"]

# 4. Thong ke theo nhom nghe
groups = df.groupBy("job_group").agg(
    countDistinct("CASE_NUMBER").alias("so_ho_so")
)

groups = groups.withColumn(
    "ty_trong",
    round(col("so_ho_so") * 100 / lit(total), 2)
).orderBy("so_ho_so", ascending=False)

# 5. Thong ke theo chuc danh
jobs = df.filter(
    col("JOB_TITLE").isNotNull()
).groupBy("JOB_TITLE").agg(
    countDistinct("CASE_NUMBER").alias("so_ho_so")
).orderBy("so_ho_so", ascending=False)

# 6. Thong ke theo ten nghe SOC
occupations = df.groupBy("SOC_TITLE").agg(
    countDistinct("CASE_NUMBER").alias("so_ho_so")
).orderBy("so_ho_so", ascending=False)

# 7. Luu ket qua
reports = {
    "thong_ke_tong_quan": overview,
    "nhu_cau_nhom_nghe": groups,
    "nhu_cau_chuc_danh": jobs,
    "nhu_cau_soc": occupations
}

for name, table in reports.items():
    table.write.mode("overwrite").parquet(
        f"Data/04_reports/{name}.parquet"
    )

# 8. Hien thi ket qua
print("\n===== THONG KE TONG QUAN =====")
overview.show(vertical=True)

print("\n===== NHU CAU THEO NHOM NGHE =====")
groups.show(20, truncate=False)

print("\n===== TOP 20 CHUC DANH =====")
jobs.show(20, truncate=False)

print("\n===== TOP 20 TEN NGHE SOC =====")
occupations.show(20, truncate=False)

# 9. Kiem tra ho so thuoc nhieu nhom
conflict = df.groupBy("CASE_NUMBER").agg(
    countDistinct("job_group").alias("so_nhom")
).filter(col("so_nhom") > 1)

print("\nSo ho so thuoc nhieu nhom:", conflict.count())

# 10. Kiem tra nhom nghe chua phan loai
print("\n===== TOP NGHE THUOC OTHER IT =====")

df.filter(col("job_group") == "Other IT") \
    .groupBy("SOC_TITLE") \
    .agg(countDistinct("CASE_NUMBER").alias("so_ho_so")) \
    .orderBy("so_ho_so", ascending=False) \
    .show(20, truncate=False)

spark.stop()
