from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, countDistinct, trim, sum
)

spark = SparkSession.builder \
    .appName("PhanTichDaChieuIT") \
    .master("local[4]") \
    .config("spark.sql.shuffle.partitions", "64") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

# 1. Doc du lieu
df = spark.read.parquet(
    "Data/03_final/h1b_it_grouped.parquet"
)
# 2. Loc du lieu cung ky
df = df.filter(
    (col("received_year").between(2020, 2024)) &
    (col("received_month").between(1, 9))
)

# Chon cac cot can thiet
df = df.select(
    "CASE_NUMBER",
    "job_group",
    "WORKSITE_STATE",
    "WORKSITE_CITY",
    "EMPLOYER_NAME",
    "received_year"
)

# Loai dong trung va luu tam
df = df.dropDuplicates()
df = df.cache()

# 3. Loc du lieu co thong tin khu vuc
region = df.filter(
    col("WORKSITE_STATE").isNotNull() &
    (trim(col("WORKSITE_STATE")) != "")
)

# 4. Nhu cau theo bang
states = region.groupBy(
    "WORKSITE_STATE"
).agg(
    countDistinct("CASE_NUMBER").alias("so_ho_so")
).orderBy("so_ho_so", ascending=False)

# 5. Nhu cau theo thanh pho
cities = region.filter(
    col("WORKSITE_CITY").isNotNull() &
    (trim(col("WORKSITE_CITY")) != "")
)

cities = cities.groupBy(
    "WORKSITE_STATE",
    "WORKSITE_CITY"
).agg(
    countDistinct("CASE_NUMBER").alias("so_ho_so")
).orderBy("so_ho_so", ascending=False)

# 6. Nhu cau theo doanh nghiep
companies = df.filter(
    col("EMPLOYER_NAME").isNotNull() &
    (trim(col("EMPLOYER_NAME")) != "")
)

companies = companies.groupBy(
    "EMPLOYER_NAME"
).agg(
    countDistinct("CASE_NUMBER").alias("so_ho_so")
).orderBy("so_ho_so", ascending=False)

# 7. Phan tich da chieu
multidim = region.groupBy(
    "WORKSITE_STATE",
    "job_group",
    "received_year"
).agg(
    countDistinct("CASE_NUMBER").alias("so_ho_so")
)

multidim = multidim.cache()

# 8. Pivot so sanh theo nam
pivot_table = multidim.groupBy(
    "WORKSITE_STATE",
    "job_group"
).pivot(
    "received_year",
    [2020, 2021, 2022, 2023, 2024]
).agg(
    sum("so_ho_so")
).fillna(0)

# 9. Luu ket qua
reports = {
    "nhu_cau_theo_bang": states,
    "nhu_cau_theo_thanh_pho": cities,
    "nhu_cau_theo_doanh_nghiep": companies,
    "nhu_cau_da_chieu": multidim,
    "nhu_cau_pivot": pivot_table
}

for name, table in reports.items():
    table.write.mode("overwrite").parquet(
        f"Data/04_reports/{name}.parquet"
    )

 # 10. Hien thi ket qua
print("\n===== TOP 10 BANG =====")
states.show(10, False)

print("\n===== TOP 10 THANH PHO =====")
cities.show(10, False)

print("\n===== TOP 10 DOANH NGHIEP =====")
companies.show(10, False)

print("\n===== PHAN TICH DA CHIEU =====")
multidim.orderBy(
    "so_ho_so", ascending=False
).show(20, False)

print("\n===== PIVOT BANG VA NHOM NGHE =====")
pivot_table.orderBy(
    "2024", ascending=False
).show(20, False)

# 11. Giai phong bo nho
multidim.unpersist()
df.unpersist()

spark.stop()
