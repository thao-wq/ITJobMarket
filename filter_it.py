import os
import glob
import shutil

os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["PATH"] += os.pathsep + r"C:\hadoop\bin"

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder \
    .appName("Filter_IT_Shared") \
    .config("spark.driver.memory", "6g") \
    .config("spark.local.dir", "E:/spark_temp") \
    .getOrCreate()

df_raw = spark.read.csv(
    "data/raw/h1b/*.csv",
    header=True,
    inferSchema=False,
    escape='"'
)
print(f"Tổng dữ liệu H-1B gốc: {df_raw.count():,} dòng")

df_it = df_raw \
    .withColumn("CASE_NUMBER", F.upper(F.trim(F.col("CASE_NUMBER")))) \
    .dropDuplicates(["CASE_NUMBER"]) \
    .filter(
        (F.upper(F.trim(F.col("CASE_STATUS"))) == "CERTIFIED") &
        (F.upper(F.trim(F.col("FULL_TIME_POSITION"))) == "Y") &
        (
            F.trim(F.col("SOC_CODE")).startswith("15-1") |
            (F.trim(F.col("SOC_CODE")) == "15-2051")
        )
    )

core_cols = ["JOB_TITLE", "SOC_TITLE", "WORKSITE_STATE", "WAGE_RATE_OF_PAY_FROM"]
for c in core_cols:
    df_it = df_it.withColumn(c, F.when(F.trim(F.col(c)) == "", None).otherwise(F.trim(F.col(c))))

df_it_shared = df_it.dropna(subset=core_cols)

os.makedirs("data/processed", exist_ok=True)
temp_dir = "data/processed/_temp_shared"
output_shared = "data/processed/h1b_it_shared.parquet"

df_it_shared.coalesce(1).write.mode("overwrite").parquet(temp_dir)

if os.path.isdir(output_shared):
    shutil.rmtree(output_shared)
elif os.path.exists(output_shared):
    os.remove(output_shared)

shutil.move(glob.glob(f"{temp_dir}/part-*.parquet")[0], output_shared)
shutil.rmtree(temp_dir)

shared_count = spark.read.parquet(output_shared).count()

spark.stop()