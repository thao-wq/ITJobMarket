import os
import glob
import shutil
import sys

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["PATH"] += os.pathsep + r"C:\hadoop\bin"

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = SparkSession.builder \
    .appName("Process_H1B_Salary") \
    .config("spark.driver.memory", "6g") \
    .config("spark.local.dir", "E:/spark_temp") \
    .getOrCreate()

df_shared = spark.read.parquet("data/processed/h1b_it_shared.parquet")

wage_clean = F.regexp_replace(F.col("WAGE_RATE_OF_PAY_FROM"), r"[^0-9.]", "").cast("double")
unit_clean = F.upper(F.trim(F.col("WAGE_UNIT_OF_PAY")))
level_clean = F.upper(F.trim(F.col("PW_WAGE_LEVEL")))

annual_salary_col = (
    F.when(unit_clean == "YEAR", wage_clean)
     .when(unit_clean == "MONTH", wage_clean * 12)
     .when(unit_clean == "BI-WEEKLY", wage_clean * 26)
     .when(unit_clean == "WEEK", wage_clean * 52)
     .when(unit_clean == "HOUR", wage_clean * 2080)
)

job_level_col = (
    F.when(level_clean.isin("I", "LEVEL I", "1"), "Entry/Junior")
     .when(level_clean.isin("II", "LEVEL II", "2"), "Mid-Level")
     .when(level_clean.isin("III", "LEVEL III", "3", "IV", "LEVEL IV", "4"), "Senior")
     .otherwise("Mid-Level")
)

def clean_text(col_name):
    c = F.regexp_replace(F.trim(F.col(col_name)), r"\s+", " ")
    return F.when(c != "", c)

df_selected = df_shared.select(
    F.regexp_extract(F.col("DECISION_DATE").cast("string"), r"(\d{4})", 1).cast("int").alias("year"),
    clean_text("JOB_TITLE").alias("job_title"),
    clean_text("SOC_TITLE").alias("job_category"),
    clean_text("EMPLOYER_NAME").alias("company"),
    clean_text("WORKSITE_CITY").alias("city"),
    F.upper(clean_text("WORKSITE_STATE")).alias("state"),
    job_level_col.alias("job_level"),
    annual_salary_col.alias("annual_salary")
).dropna(subset=["year", "annual_salary"]) \
 .filter(F.col("year").between(2020, 2024) & (F.col("annual_salary") >= 15000)) \
 .fillna({"company": "Unknown", "city": "Unknown"})

mean_sal, std_sal = df_selected.agg(F.avg("annual_salary"), F.stddev("annual_salary")).first()
lower_bound = max(15000.0, mean_sal - 3 * std_sal)
upper_bound = mean_sal + 3 * std_sal

df_final = df_selected.filter(F.col("annual_salary").between(lower_bound, upper_bound))

os.makedirs("data/processed", exist_ok=True)
temp_dir = "data/processed/_temp_salary"
output_file = "data/processed/h1b_it_clean.parquet"

df_final.coalesce(1).write.mode("overwrite").parquet(temp_dir)
if os.path.isdir(output_file):
    shutil.rmtree(output_file)
elif os.path.exists(output_file):
    os.remove(output_file)

shutil.move(glob.glob(f"{temp_dir}/part-*.parquet")[0], output_file)
shutil.rmtree(temp_dir)

df_check = spark.read.parquet(output_file)
print(f"Số dòng sạch: {df_check.count():,}")
print("Danh sách các cột gốc:", df_shared.columns)
df_check.groupBy("job_level").count().show()

spark.stop()