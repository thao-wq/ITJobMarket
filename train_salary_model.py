import os
os.environ["HADOOP_HOME"] = r"C:\hadoop"
os.environ["PATH"] += os.pathsep + r"C:\hadoop\bin"

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, OneHotEncoder, VectorAssembler
from pyspark.ml.regression import LinearRegression
from pyspark.ml.evaluation import RegressionEvaluator

spark = SparkSession.builder \
    .appName("Train_Salary_Model") \
    .config("spark.driver.memory", "6g") \
    .config("spark.local.dir", "E:/spark_temp") \
    .getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

# 1. Đọc dữ liệu sạch
df = spark.read.parquet("data/processed/h1b_it_clean.parquet")

# 2. Trích xuất đặc trưng kỹ năng từ job_title (Feature Engineering)
title_upper = F.upper(F.col("job_title"))
df_feat = (
    df.withColumn("is_ai_ml", F.when(title_upper.rlike(r"\b(AI|MACHINE LEARNING|ML|DEEP LEARNING|NLP|COMPUTER VISION)\b"), 1.0).otherwise(0.0))
      .withColumn("is_data", F.when(title_upper.rlike(r"\b(DATA ENGINEER|DATA SCIENTIST|BIG DATA|ANALYTICS)\b"), 1.0).otherwise(0.0))
      .withColumn("is_cloud", F.when(title_upper.rlike(r"\b(CLOUD|AWS|AZURE|GCP|DEVOPS|KUBERNETES)\b"), 1.0).otherwise(0.0))
      .withColumn("is_security", F.when(title_upper.rlike(r"\b(SECURITY|CYBER|INFOSEC)\b"), 1.0).otherwise(0.0))
      .withColumn("is_lead", F.when(title_upper.rlike(r"\b(LEAD|PRINCIPAL|STAFF|ARCHITECT|MANAGER)\b"), 1.0).otherwise(0.0))
)

# 3. Chia tập Train / Test (80% - 20%)
train_df, test_df = df_feat.randomSplit([0.8, 0.2], seed=42)
train_df.cache()

# 4. Xây dựng Pipeline (StringIndexer -> OneHotEncoder -> VectorAssembler -> LinearRegression)
cat_cols = ["job_level", "job_category", "state"]
indexers = [StringIndexer(inputCol=c, outputCol=f"{c}_idx", handleInvalid="keep") for c in cat_cols]
encoders = [OneHotEncoder(inputCol=f"{c}_idx", outputCol=f"{c}_vec") for c in cat_cols]

feature_cols = ["year", "is_ai_ml", "is_data", "is_cloud", "is_security", "is_lead"] + [f"{c}_vec" for c in cat_cols]
assembler = VectorAssembler(inputCols=feature_cols, outputCol="features")

lr = LinearRegression(featuresCol="features", labelCol="annual_salary", maxIter=50, regParam=0.1)

pipeline = Pipeline(stages=indexers + encoders + [assembler, lr])

print("Đang huấn luyện mô hình Linear Regression...")
model = pipeline.fit(train_df)

# 5. Đánh giá trên tập Test
predictions = model.transform(test_df)
r2 = RegressionEvaluator(labelCol="annual_salary", predictionCol="prediction", metricName="r2").evaluate(predictions)
rmse = RegressionEvaluator(labelCol="annual_salary", predictionCol="prediction", metricName="rmse").evaluate(predictions)
mae = RegressionEvaluator(labelCol="annual_salary", predictionCol="prediction", metricName="mae").evaluate(predictions)

print(f"KẾT QUẢ ĐÁNH GIÁ: R2 = {r2:.4f} | RMSE = ${rmse:,.0f} | MAE = ${mae:,.0f}")

# 6. Lưu chỉ số đánh giá & lưu mô hình
os.makedirs("reports/ml", exist_ok=True)
with open("reports/ml/metrics.csv", "w", encoding="utf-8-sig") as f:
    f.write("metric,value\n")
    f.write(f"R2,{r2:.4f}\nRMSE,{rmse:.2f}\nMAE,{mae:.2f}\n")

os.makedirs("models", exist_ok=True)
model.write().overwrite().save("models/salary_lr_model")
print("Đã lưu mô hình tại: models/salary_lr_model")
print("Đã lưu chỉ số tại: reports/ml/metrics.csv")

train_df.unpersist()
spark.stop()