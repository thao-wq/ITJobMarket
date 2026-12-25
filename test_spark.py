
import os
import sys

os.environ["PYSPARK_PYTHON"] = sys.executable
os.environ["PYSPARK_DRIVER_PYTHON"] = sys.executable

from pyspark.sql import SparkSession

spark = SparkSession.builder \
    .appName("ITJobMarket") \
    .master("local[1]") \
    .config("spark.python.worker.reuse", "false") \
    .getOrCreate()

print("PySpark da khoi dong thanh cong!")
print("Spark version:", spark.version)
print("Python:", sys.executable)

data = [
    (1, "Python Developer", 1500),
    (2, "Java Developer", 1800),
    (3, "Data Analyst", 1200)
]

columns = ["id", "job_title", "salary"]

df = spark.createDataFrame(data, columns)

print("Du lieu thu nghiem:")
df.show()

spark.stop()
