from pyspark.sql import SparkSession
from pyspark.sql.functions import col, lower, trim, regexp_replace, regexp_extract, when

spark = SparkSession.builder \
    .appName("LocDuLieuIT") \
    .master("local[4]") \
    .config("spark.sql.shuffle.partitions", "64") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

# 1. Doc du lieu da hop nhat
df = spark.read.parquet(
    "Data/02_processed/h1b_merged.parquet"
)

# 2. Lua chon cac thuoc tinh can thiet
columns = [
    "CASE_NUMBER",
    "CASE_STATUS",
    "fiscal_year",
    "RECEIVED_DATE",
    "DECISION_DATE",
    "VISA_CLASS",
    "JOB_TITLE",
    "SOC_CODE",
    "SOC_TITLE",
    "FULL_TIME_POSITION",
    "BEGIN_DATE",
    "END_DATE",
    "TOTAL_WORKER_POSITIONS",
    "NEW_EMPLOYMENT",
    "CONTINUED_EMPLOYMENT",
    "CHANGE_PREVIOUS_EMPLOYMENT",
    "NEW_CONCURRENT_EMPLOYMENT",
    "CHANGE_EMPLOYER",
    "AMENDED_PETITION",
    "EMPLOYER_NAME",
    "NAICS_CODE",
    "WORKSITE_ADDRESS1",
    "WORKSITE_ADDRESS2",
    "WORKSITE_CITY",
    "WORKSITE_STATE",
    "WORKSITE_POSTAL_CODE",
    "WORKSITE_WORKERS",
    "TOTAL_WORKSITE_LOCATIONS",
    "WAGE_RATE_OF_PAY_FROM",
    "WAGE_RATE_OF_PAY_TO",
    "WAGE_UNIT_OF_PAY",
    "PREVAILING_WAGE",
    "PW_UNIT_OF_PAY",
    "PW_WAGE_LEVEL"
]

df = df.select(*columns)

# 3. Chi giu visa H-1B
df = df.filter(col("VISA_CLASS") == "H-1B")

# 4. Trich xuat ma SOC co ban
df = df.withColumn(
    "soc_base",
    regexp_extract(
        trim(col("SOC_CODE")),
        r"^(\d{2}-\d{4})",
        1
    )
)

# 5. Chuan hoa tam thoi ten nghe va chuc danh
category = regexp_replace(
    lower(col("SOC_TITLE")),
    r"[^a-z0-9]",
    ""
)

title = lower(trim(col("JOB_TITLE")))

# 6. Xac dinh nghe IT theo ma SOC
by_soc = col("soc_base").rlike(
    r"^15-1\d{3}$"
) | col("soc_base").isin(
    "11-3021",
    "17-2061",
    "17-2062",
    "17-2063"
)

# 7. Xac dinh nghe IT theo ten nghe
category_pattern = (
    "softwaredeveloper|softwareengineer|"
    "softwarequalityassurance|computerprogrammer|"
    "computersystem|computeroccupation|"
    "computerandinformationresearch|"
    "computerandinformation system|"
    "computerandinformationsystem|"
    "computerhardwareengineer|"
    "computernetwork|computerusersupport|"
    "databaseadministrator|databasearchitect|"
    "informationsecurity|informationtechnology|"
    "datascientist|businessintelligence|"
    "datawarehousing|webdeveloper|"
    "webadministrator|webanddigitalinterface|"
    "networkandcomputersystem|"
    "blockchainengineer|penetrationtester|"
    "digitalforensics|videogamedesigner"
)

by_category = category.rlike(category_pattern)

# 8. Xac dinh nghe IT theo chuc danh
title_pattern = (
    r"\b(software engineer|software developer|"
    r"software architect|computer programmer|"
    r"data scientist|data engineer|data analyst|"
    r"machine learning engineer|"
    r"artificial intelligence engineer|"
    r"ai engineer|devops|"
    r"cloud engineer|cloud architect|"
    r"database administrator|database developer|"
    r"cybersecurity|information security|"
    r"business intelligence|"
    r"web developer|full stack developer|"
    r"frontend developer|backend developer|"
    r"network engineer|systems analyst)\b"
)

by_title = title.rlike(title_pattern)

# 9. Loai cac nhom nghe lien nganh khong ro IT
ambiguous = category.rlike(
    "searchmarketing|documentmanagement|"
    "informaticsnurse|healthinformatics|"
    "clinicaldata|geospatial|geographicinformation|"
    "foreignlanguage"
)

# 10. Ket hop dieu kien loc
df_it = df.filter(
    by_title |
    ((by_soc | by_category) & ~ambiguous)
)

# Ghi nhan co so giu ban ghi
df_it = df_it.withColumn(
    "filter_basis",
    when(by_soc & ~ambiguous, "SOC_CODE")
    .when(by_category & ~ambiguous, "SOC_TITLE")
    .otherwise("JOB_TITLE")
)

# 11. Luu ket qua
output = "Data/02_processed/h1b_it_filtered.parquet"

df_it.write.mode("overwrite").parquet(output)

# 12. Kiem tra dau ra
result = spark.read.parquet(output)

total = result.count()

print("\n===== KET QUA LOC NGANH IT =====")
print("So dong ban dau:", 3564698)
print("So dong visa H-1B:", 3471247)
print("So dong IT:", total)
print("So cot:", len(result.columns))
print("So dong H-1B bi loai:", 3471247 - total)

print("\n===== CO SO LOC =====")
result.groupBy("filter_basis").count().show()

print("\n===== PHAN BO THEO NAM =====")
result.groupBy("fiscal_year").count() \
    .orderBy("fiscal_year").show()

print("\n===== TOP 30 NHOM NGHE =====")
result.groupBy("SOC_TITLE").count() \
    .orderBy("count", ascending=False) \
    .show(30, truncate=False)

spark.stop()
