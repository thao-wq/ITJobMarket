from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, trim, lower, upper,
    regexp_replace, when, count
)

spark = SparkSession.builder \
    .appName("LamSachDuLieuIT") \
    .master("local[2]") \
    .config("spark.sql.shuffle.partitions", "128") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

# 1. Doc du lieu
df = spark.read.parquet(
    "Data/02_processed/h1b_it_filtered.parquet"
)

before = df.count()

# 2. Loai dong giong nhau tren 36 thuoc tinh
df = df.dropDuplicates()

# 3. Chuan hoa cac cot chuoi
for name, dtype in df.dtypes:
    if dtype == "string":
        df = df.withColumn(
            name,
            when(trim(col(name)) == "", None)
            .otherwise(trim(col(name)))
        )

# 4. Chuan hoa ten nghe va chuc danh
for name in ["JOB_TITLE", "SOC_TITLE"]:
    df = df.withColumn(
        name,
        lower(regexp_replace(col(name), r"\s+", " "))
    )

# 5. Chuan hoa doanh nghiep va dia diem
for name in [
    "EMPLOYER_NAME",
    "WORKSITE_CITY",
    "WORKSITE_STATE"
]:
    df = df.withColumn(
        name,
        upper(regexp_replace(col(name), r"\s+", " "))
    )

# 6. Luu du lieu da lam sach
output = "Data/03_final/h1b_it_final.parquet"

df.write.mode("overwrite").parquet(output)

# 7. Kiem tra ket qua
result = spark.read.parquet(output)

after = result.count()

print("\n===== KET QUA LAM SACH =====")
print("So dong truoc:", before)
print("So dong sau:", after)
print("So dong du thua da loai:", before - after)
print("So cot:", len(result.columns))

# 8. Kiem tra gia tri NULL
print("\n===== THONG KE GIA TRI NULL =====")

result.select([
    count(when(col(c).isNull(), 1)).alias(c)
    for c in result.columns
]).show(vertical=True)

# 9. Kiem tra phan bo theo nam
print("\n===== PHAN BO THEO NAM =====")

result.groupBy("fiscal_year").count() \
    .orderBy("fiscal_year").show()

# 10. Kiem tra du lieu mau
print("\n===== DU LIEU MAU =====")

result.select(
    "CASE_NUMBER",
    "fiscal_year",
    "JOB_TITLE",
    "SOC_TITLE",
    "EMPLOYER_NAME",
    "WORKSITE_CITY",
    "WORKSITE_STATE"
).show(10, truncate=False)

spark.stop()
