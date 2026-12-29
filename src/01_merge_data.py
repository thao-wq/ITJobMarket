from pyspark.sql import SparkSession
from pyspark.sql.functions import lit

spark = SparkSession.builder \
    .appName("HopNhatDuLieuH1B") \
    .master("local[*]") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

# Doc va hop nhat 5 file du lieu
df_all = None

for nam in range(2020, 2025):

    path = f"Data/01_raw/Combined_LCA_Disclosure_Data_FY{nam}.csv"

    df = spark.read \
        .option("header", True) \
        .csv(path)

    # Bo sung nam tai chinh
    df = df.withColumn("fiscal_year", lit(nam))

    # Hop nhat du lieu theo ten cot
    if df_all is None:
        df_all = df
    else:
        df_all = df_all.unionByName(df)

# Luu du lieu da hop nhat
output = "Data/02_processed/h1b_merged.parquet"

df_all.write.mode("overwrite").parquet(output)

# Kiem tra du lieu dau ra
result = spark.read.parquet(output)

print("===== KET QUA HOP NHAT =====")
print("Tong so dong:", result.count())
print("Tong so cot:", len(result.columns))

result.groupBy("fiscal_year") \
    .count() \
    .orderBy("fiscal_year") \
    .show()

print("HOAN THANH HOP NHAT DU LIEU")

spark.stop()
