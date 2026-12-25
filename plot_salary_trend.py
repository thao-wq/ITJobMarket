import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

os.makedirs("reports/figures", exist_ok=True)
sns.set_theme(style="whitegrid")

df_year = pd.read_csv("reports/eda/5_bien_dong_luong_theo_nam.csv")
df_lvl_year = pd.read_csv("reports/eda/6_bien_dong_luong_cap_bac_nam.csv")

# ---------------------------------------------------------
# BIỂU ĐỒ 1: XU HƯỚNG LƯƠNG TRUNG BÌNH & TRUNG VỊ (2020 - 2024)
# ---------------------------------------------------------
plt.figure(figsize=(9, 5))
plt.plot(df_year["year"], df_year["luong_trung_binh"], marker="o", linewidth=2.5, color="#e74c3c", label="Lương trung bình (Mean)")
plt.plot(df_year["year"], df_year["luong_trung_vi"], marker="s", linewidth=2.5, color="#2980b9", label="Lương trung vị (Median)")

for _, row in df_year.iterrows():
    plt.annotate(f"${row['luong_trung_vi']:,.0f}", (row["year"], row["luong_trung_vi"]),
                 textcoords="offset points", xytext=(0, -15), ha="center", fontsize=9, fontweight="bold", color="#2980b9")
    plt.annotate(f"${row['luong_trung_binh']:,.0f}", (row["year"], row["luong_trung_binh"]),
                 textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9, color="#e74c3c")

plt.title("Xu hướng biến động mức lương ngành IT tại Mỹ (2020 - 2024)", fontsize=13, fontweight="bold")
plt.xlabel("Năm tài chính (Fiscal Year)")
plt.ylabel("Mức lương năm (USD)")
plt.xticks(df_year["year"])
plt.legend()
plt.tight_layout()
plt.savefig("reports/figures/5_xu_huong_luong_2020_2024.png", dpi=300)
plt.close()

# ---------------------------------------------------------
# BIỂU ĐỒ 2: TỐC ĐỘ TĂNG LƯƠNG TRUNG VỊ THEO CẤP BẬC QUA 5 NĂM
# ---------------------------------------------------------
plt.figure(figsize=(9, 5))
sns.lineplot(
    data=df_lvl_year, x="year", y="luong_trung_vi", hue="job_level",
    hue_order=["Senior", "Mid-Level", "Entry/Junior"],
    marker="o", linewidth=2.5, palette="Set1"
)
plt.title("Biến động lương trung vị theo cấp bậc kinh nghiệm (2020 - 2024)", fontsize=13, fontweight="bold")
plt.xlabel("Năm tài chính (Fiscal Year)")
plt.ylabel("Lương trung vị (USD/năm)")
plt.xticks(df_year["year"])
plt.legend(title="Cấp bậc")
plt.tight_layout()
plt.savefig("reports/figures/6_xu_huong_luong_cap_bac.png", dpi=300)
plt.close()

