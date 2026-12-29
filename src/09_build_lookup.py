from pyspark.sql import SparkSession
from pyspark.sql.functions import col, countDistinct, trim

spark = SparkSession.builder \
    .appName("DuLieuTraCuuNgheNghiep") \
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

# 3. Chon cac cot can thiet
df = df.select(
    "CASE_NUMBER",
    "job_group",
    "JOB_TITLE",
    "EMPLOYER_NAME",
    "WORKSITE_STATE",
    "WORKSITE_CITY"
).dropDuplicates().cache()

# 4. Khai bao cac noi dung tra cuu
reports = {
    "tra_cuu_chuc_danh": [
        "job_group", "JOB_TITLE"
    ],
    "tra_cuu_doanh_nghiep": [
        "job_group", "EMPLOYER_NAME"
    ],
    "tra_cuu_thanh_pho": [
        "job_group", "WORKSITE_STATE", "WORKSITE_CITY"
    ]
}

# 5. Tong hop du lieu
for name, keys in reports.items():

    data = df

    for key in keys:
        data = data.filter(
            col(key).isNotNull() &
            (trim(col(key)) != "")
        )

    result = data.groupBy(*keys).agg(
        countDistinct("CASE_NUMBER").alias("so_ho_so")
    )

    result.write.mode("overwrite").parquet(
        f"Data/06_lookup/{name}.parquet"
    )

    print(f"\n===== {name} =====")

    result.filter(
        col("job_group") == "Data & AI"
    ).orderBy(
        "so_ho_so", ascending=False
    ).show(5, False)

# 6. Giai phong tai nguyen
df.unpersist()
spark.stop()
