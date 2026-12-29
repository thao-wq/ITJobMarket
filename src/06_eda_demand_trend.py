from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, when, countDistinct, round, lag
)
from pyspark.sql.window import Window

spark = SparkSession.builder \
    .appName("PhanTichXuHuongIT") \
    .master("local[4]") \
    .config("spark.sql.shuffle.partitions", "64") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

# 1. Doc du lieu
df = spark.read.parquet(
    "Data/03_final/h1b_it_grouped.parquet"
)

# 2. Loc du lieu cung ky thang 1-9
df = df.filter(
    (col("received_year").between(2020, 2024)) &
    (col("received_month").between(1, 9))
)

# 4. Loai bo ban ghi lap trong pham vi thong ke
df = df.select(
    "CASE_NUMBER",
    "received_year",
    "job_group"
).dropDuplicates().cache()

# 5. Kiem tra ho so thuoc nhieu nhom
conflict = df.groupBy("CASE_NUMBER").agg(
    countDistinct("job_group").alias("so_nhom")
).filter(col("so_nhom") > 1).count()

if conflict > 0:
    spark.stop()
    raise ValueError("Phat hien ho so thuoc nhieu nhom nghe")

# 6. Ham tinh tang truong
def tinh_tang_truong(table, window):
    return table.withColumn(
        "nam_truoc",
        lag("received_year", 1).over(window)
    ).withColumn(
        "so_ho_so_nam_truoc",
        lag("so_ho_so", 1).over(window)
    ).withColumn(
        "chenh_lech",
        when(
            col("received_year") - col("nam_truoc") == 1,
            col("so_ho_so") - col("so_ho_so_nam_truoc")
        )
    ).withColumn(
        "tang_truong_pct",
        when(
            col("so_ho_so_nam_truoc") > 0,
            round(
                col("chenh_lech") * 100 /
                col("so_ho_so_nam_truoc"), 2
            )
        )
    )

# 7. Xu huong tong the theo nam
yearly = df.groupBy("received_year").agg(
    countDistinct("CASE_NUMBER").alias("so_ho_so")
)

window_year = Window.orderBy("received_year")

yearly = tinh_tang_truong(
    yearly, window_year
).orderBy("received_year")

# 8. Xu huong theo nhom nghe
groups = df.groupBy(
    "job_group", "received_year"
).agg(
    countDistinct("CASE_NUMBER").alias("so_ho_so")
)

window_group = Window.partitionBy(
    "job_group"
).orderBy("received_year")

groups = tinh_tang_truong(
    groups, window_group
).orderBy("job_group", "received_year")

# 9. Luu ket qua
reports = {
    "xu_huong_theo_nam": yearly,
    "xu_huong_nhom_nghe": groups
}

for name, table in reports.items():
    table.write.mode("overwrite").parquet(
        f"Data/04_reports/{name}.parquet"
    )

# 10. Hien thi ket qua
print("\n===== XU HUONG THEO NAM =====")
yearly.show(10, truncate=False)

print("\n===== XU HUONG THEO NHOM NGHE =====")
groups.show(60, truncate=False)

print("\nSo ho so thuoc nhieu nhom:", conflict)

df.unpersist()
spark.stop()
