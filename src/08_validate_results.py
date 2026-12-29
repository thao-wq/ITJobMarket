
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, round, abs, sum, lag, coalesce, lit
)
from pyspark.sql.window import Window

spark = SparkSession.builder \
    .appName("KiemDinhKetQuaIT") \
    .master("local[4]") \
    .config("spark.sql.shuffle.partitions", "64") \
    .getOrCreate()

spark.sparkContext.setLogLevel("ERROR")

# 1. Khai bao cac bang va khoa thong ke
reports = {
    "thong_ke_tong_quan": [],
    "nhu_cau_nhom_nghe": ["job_group"],
    "nhu_cau_chuc_danh": ["JOB_TITLE"],
    "nhu_cau_soc": ["SOC_TITLE"],
    "xu_huong_theo_nam": ["received_year"],
    "xu_huong_nhom_nghe": ["job_group", "received_year"],
    "nhu_cau_theo_bang": ["WORKSITE_STATE"],
    "nhu_cau_theo_thanh_pho": ["WORKSITE_STATE", "WORKSITE_CITY"],
    "nhu_cau_theo_doanh_nghiep": ["EMPLOYER_NAME"],
    "nhu_cau_da_chieu": ["WORKSITE_STATE", "job_group", "received_year"],
    "nhu_cau_pivot": ["WORKSITE_STATE", "job_group"]
}

tables = {}
results = []
years = ["2020", "2021", "2022", "2023", "2024"]

# 2. Ham ghi nhan ket qua
def kiem_tra(name, content, errors):
    status = "DAT" if errors == 0 else "KHONG DAT"
    results.append((name, content, int(errors), status))

# 3. Kiem tra chat luong 11 bang
for name, keys in reports.items():

    df = spark.read.parquet(
        f"Data/04_reports/{name}.parquet"
    )
    tables[name] = df

    n = df.count()
    print(name, "- So dong:", n)

    kiem_tra(name, "Bang co du lieu", n == 0)

    required = keys + (
        years if name == "nhu_cau_pivot"
        else ["so_ho_so"]
    )

    missing = [c for c in required if c not in df.columns]
    kiem_tra(name, "Cot bat buoc", len(missing))

    if missing:
        raise ValueError(f"{name} thieu cot: {missing}")

    if keys:
        errors = df.groupBy(*keys).count() \
            .filter(col("count") > 1).count()

        kiem_tra(name, "Khoa trung lap", errors)

    if "so_ho_so" in df.columns:
        errors = df.filter(
            col("so_ho_so").isNull() |
            (col("so_ho_so") < 0)
        ).count()

        kiem_tra(name, "So ho so khong hop le", errors)

# 4. Kiem tra ty trong va tang truong
overview = tables["thong_ke_tong_quan"]

kiem_tra(
    "thong_ke_tong_quan",
    "Bang tong quan chi co mot dong",
    overview.count() != 1
)

total = overview.first()["so_ho_so"]
groups = tables["nhu_cau_nhom_nghe"]

expected = round(col("so_ho_so") * 100 / lit(total), 2)

errors = groups.filter(
    col("ty_trong").isNull() |
    (col("ty_trong") < 0) |
    (col("ty_trong") > 100) |
    (abs(col("ty_trong") - expected) > 0.001)
).count()

kiem_tra("nhu_cau_nhom_nghe", "Cong thuc tinh ty trong", errors)

windows = {
    "xu_huong_theo_nam":
        Window.orderBy("received_year"),

    "xu_huong_nhom_nghe":
        Window.partitionBy("job_group").orderBy("received_year")
}

for name, window in windows.items():

    df = tables[name].withColumn(
        "nam_truoc_kt", lag("received_year").over(window)
    ).withColumn(
        "ho_so_truoc_kt", lag("so_ho_so").over(window)
    )

    expected = round(
        (col("so_ho_so") - col("ho_so_truoc_kt"))
        * 100 / col("ho_so_truoc_kt"), 2
    )

    errors = df.filter(
        (col("received_year") - col("nam_truoc_kt") == 1) &
        (col("ho_so_truoc_kt") > 0) &
        (
            col("tang_truong_pct").isNull() |
            (abs(col("tang_truong_pct") - expected) > 0.001)
        )
    ).count()

    kiem_tra(name, "Cong thuc tang truong cung ky", errors)

# 5. Doi chieu cac bang ket qua
yearly = tables["xu_huong_theo_nam"]

group_yearly = tables["xu_huong_nhom_nghe"] \
    .groupBy("received_year").agg(
        sum("so_ho_so").alias("tong_nhom")
    )

errors = yearly.join(
    group_yearly, "received_year", "full"
).filter(
    ~col("so_ho_so").eqNullSafe(col("tong_nhom"))
).count()

kiem_tra(
    "xu_huong_theo_nam",
    "Doi chieu tong ho so theo nhom",
    errors
)

multidim = tables["nhu_cau_da_chieu"]
pivot = tables["nhu_cau_pivot"]
keys = ["WORKSITE_STATE", "job_group"]

for year in years:

    source = multidim.filter(
        col("received_year") == int(year)
    ).groupBy(*keys).agg(
        sum("so_ho_so").alias("ho_so_goc")
    )

    target = pivot.select(
        *keys, col(year).alias("ho_so_pivot")
    )

    errors = source.join(target, keys, "full").filter(
        coalesce(col("ho_so_goc"), lit(0)) !=
        coalesce(col("ho_so_pivot"), lit(0))
    ).count()

    kiem_tra("nhu_cau_pivot", f"Doi chieu nam {year}", errors)

# 6. Hien thi va luu bao cao
report = spark.createDataFrame(
    results,
    ["ten_bang", "noi_dung_kiem_tra", "so_loi", "trang_thai"]
)

print("\n===== BAO CAO KIEM DINH =====")
report.show(100, False)

print("\n===== TONG HOP TRANG THAI =====")
report.groupBy("trang_thai").count().show()

report.write.mode("overwrite").parquet(
    "Data/05_summary/bao_cao_kiem_dinh.parquet"
)

spark.stop()
