from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, lower, when, year, month, lit
)

spark = SparkSession.builder \
    .appName("ChuanHoaDuLieuIT") \
    .master("local[4]") \
    .config("spark.sql.shuffle.partitions", "64") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

# 1. Doc du lieu
df = spark.read.parquet(
    "Data/03_final/h1b_it_final.parquet"
)

before = df.count()

# 2. Kiem dinh mien gia tri
units = ["year", "hour", "month", "week", "bi-weekly"]

bad = lit(False)

for name in ["WAGE_UNIT_OF_PAY", "PW_UNIT_OF_PAY"]:
    bad = bad | (
        col(name).isNotNull() &
        ~lower(col(name)).isin(units)
    )

bad = bad | (
    col("PW_WAGE_LEVEL").isNotNull() &
    ~col("PW_WAGE_LEVEL").isin("I", "II", "III", "IV")
)

bad = bad | (
    col("FULL_TIME_POSITION").isNotNull() &
    ~lower(col("FULL_TIME_POSITION")).isin(
        "y", "n", "yes", "no"
    )
)

bad = bad | (
    ~col("CASE_STATUS").isin(
        "Certified",
        "Certified - Withdrawn",
        "Withdrawn",
        "Denied"
    )
)

bad = bad | (
    col("WORKSITE_STATE").isNotNull() &
    ~col("WORKSITE_STATE").rlike(r"^[A-Z]{2}$")
)

# 3. Tach ban ghi co dau hieu bat thuong
invalid = df.filter(bad)

invalid.write.mode("overwrite").parquet(
    "Data/04_reports/h1b_invalid_records.parquet"
)

invalid_count = invalid.count()

df = df.filter(~bad)

# 4. Chuyen kieu ngay thang
date_columns = [
    "RECEIVED_DATE",
    "DECISION_DATE",
    "BEGIN_DATE",
    "END_DATE"
]

for name in date_columns:
    df = df.withColumn(
        name, col(name).try_cast("date")
    )

# 5. Chuyen kieu so luong lao dong
integer_columns = [
    "TOTAL_WORKER_POSITIONS",
    "WORKSITE_WORKERS",
    "NEW_EMPLOYMENT",
    "CONTINUED_EMPLOYMENT",
    "CHANGE_PREVIOUS_EMPLOYMENT",
    "NEW_CONCURRENT_EMPLOYMENT",
    "CHANGE_EMPLOYER",
    "AMENDED_PETITION",
    "TOTAL_WORKSITE_LOCATIONS"
]

for name in integer_columns:
    value = col(name).try_cast("double")

    df = df.withColumn(
        name,
        when(
            (value >= 0) & (value % 1 == 0),
            value.try_cast("long")
        )
    )

# 6. Chuyen kieu du lieu luong
salary_columns = [
    "WAGE_RATE_OF_PAY_FROM",
    "WAGE_RATE_OF_PAY_TO",
    "PREVAILING_WAGE"
]

for name in salary_columns:
    value = col(name).try_cast("double")

    df = df.withColumn(
        name,
        when(value > 0, value)
    )

# 7. Tao thuoc tinh thoi gian
df = df.withColumn(
    "received_year", year(col("RECEIVED_DATE"))
)

df = df.withColumn(
    "received_month", month(col("RECEIVED_DATE"))
)

# 8. Luu du lieu phuc vu phan tich
output = "Data/03_final/h1b_it_analysis.parquet"

df.write.mode("overwrite").parquet(output)

# 9. Kiem tra dau ra
result = spark.read.parquet(output)

after = result.count()

print("\n===== KET QUA CHUAN HOA =====")
print("So dong dau vao:", before)
print("So dong tach rieng:", invalid_count)
print("So dong dau ra:", after)
print("So cot:", len(result.columns))

print("Doi chieu so dong:",
      before == after + invalid_count)

print("So ho so duy nhat:",
      result.select("CASE_NUMBER").distinct().count())

print("\n===== KIEU DU LIEU =====")
result.printSchema()

print("\n===== PHAN BO THEO NAM TIEP NHAN =====")
result.groupBy("received_year").count() \
    .orderBy("received_year").show()

spark.stop()
