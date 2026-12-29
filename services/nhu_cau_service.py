import pandas as pd
from pathlib import Path
from functools import lru_cache

BASE_DIR = Path(__file__).resolve().parent.parent
REPORT_DIR = BASE_DIR / "Data" / "04_reports"
LOOKUP_DIR = BASE_DIR / "Data" / "06_lookup"


# 1. Doc du lieu
@lru_cache(maxsize=16)
def load_data(name, lookup=False):
    folder = LOOKUP_DIR if lookup else REPORT_DIR
    return pd.read_parquet(folder / f"{name}.parquet")


# 2. Lay danh sach nhom nghe
def get_job_groups():
    df = load_data("xu_huong_nhom_nghe")
    return sorted(df["job_group"].dropna().unique())


# 3. Lay top ket qua theo nhom nghe
def get_top(name, job_group, top_n=5):
    df = load_data(name, lookup=True)

    data = df[df["job_group"] == job_group]

    return data.nlargest(top_n, "so_ho_so")


# 4. Tra cuu nghe nghiep
def lookup_job(job_group, top_n=5):

    if job_group not in get_job_groups():
        raise ValueError("Nhom nghe khong ton tai")

    if top_n <= 0:
        raise ValueError("Top N phai lon hon 0")

    # Lay xu huong theo nam
    df = load_data("xu_huong_nhom_nghe")

    trend = df[df["job_group"] == job_group] \
        .sort_values("received_year")

    # Lay du lieu nam gan nhat
    latest = trend.iloc[-1]

    # Lay nhu cau theo bang trong nam gan nhat
    region = load_data("nhu_cau_da_chieu")

    states = region[
        (region["job_group"] == job_group) &
        (region["received_year"] == latest["received_year"])
    ].nlargest(top_n, "so_ho_so")

    # Tong hop ket qua tra cuu
    return {
        "job_group": job_group,
        "year": int(latest["received_year"]),
        "so_ho_so": int(latest["so_ho_so"]),
        "tang_truong_pct": latest["tang_truong_pct"],
        "trend": trend,
        "states": states,
        "jobs": get_top(
            "tra_cuu_chuc_danh", job_group, top_n
        ),
        "companies": get_top(
            "tra_cuu_doanh_nghiep", job_group, top_n
        ),
        "cities": get_top(
            "tra_cuu_thanh_pho", job_group, top_n
        )
    }


# 5. Sinh nhan xet tu dong
def generate_insight(result):

    growth = result["tang_truong_pct"]

    if pd.isna(growth):
        return "Khong du du lieu de tinh tang truong."

    if growth > 0:
        status = f"tang {growth:.2f}%"
    elif growth < 0:
        status = f"giam {abs(growth):.2f}%"
    else:
        status = "khong thay doi"

    return (
        f"Nhom {result['job_group']} co "
        f"{result['so_ho_so']:,} ho so "
        f"trong cung ky nam {result['year']}, "
        f"{status} so voi cung ky nam truoc."
    )


def get_overview():
    overview = load_data(
        "thong_ke_tong_quan"
    ).iloc[0].to_dict()

    groups = load_data(
        "nhu_cau_nhom_nghe"
    ).sort_values("so_ho_so", ascending=False)

    yearly = load_data(
        "xu_huong_theo_nam"
    ).sort_values("received_year")

    trend = load_data("xu_huong_nhom_nghe")

    year = int(trend["received_year"].max())
    latest = trend[trend["received_year"] == year]

    return {
        "overview": overview,
        "groups": groups,
        "yearly": yearly,
        "year": year,
        "largest": latest.nlargest(1, "so_ho_so"),
        "fastest": latest.dropna(
            subset=["tang_truong_pct"]
        ).nlargest(1, "tang_truong_pct")
    }


def compare_jobs(job_groups, year=None):
    df = load_data("xu_huong_nhom_nghe")

    if year is None:
        year = df["received_year"].max()

    result = df[
        (df["job_group"].isin(job_groups)) &
        (df["received_year"] == year)
    ]

    return result.sort_values(
        "so_ho_so", ascending=False
    )


def explore_region(states=None,
                   job_groups=None,
                   years=None):

    df = load_data("nhu_cau_da_chieu")

    if states is not None:
        df = df[df["WORKSITE_STATE"].isin(states)]

    if job_groups is not None:
        df = df[df["job_group"].isin(job_groups)]

    if years is not None:
        df = df[df["received_year"].isin(years)]

    return df.sort_values(
        "so_ho_so", ascending=False
    )


def get_validation():
    return pd.read_parquet(
        BASE_DIR / "Data" / "05_summary" /
        "bao_cao_kiem_dinh.parquet"
    )
