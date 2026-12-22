
from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error

# =====================================================
# 1. KHAI BAO DUONG DAN
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"
FIGURE_DIR = REPORT_DIR / "figures"

FIGURE_DIR.mkdir(parents=True, exist_ok=True)

# =====================================================
# 2. DOC DU LIEU
# =====================================================

print("=" * 70)
print("MOVIE RECOMMENDATION AI - MODEL EVALUATION")
print("=" * 70)

data = pd.read_csv(
    DATA_DIR / "ratings_with_movies.csv"
)

data = data.dropna(
    subset=["userId", "movieId", "rating"]
).copy()

print("\n[1] DATA INFORMATION")
print("Total ratings:", len(data))
print("Users:", data["userId"].nunique())
print("Movies:", data["movieId"].nunique())

# =====================================================
# 3. CHIA TRAIN VA TEST
# =====================================================

train_data, test_data = train_test_split(
    data,
    test_size=0.2,
    random_state=42
)

print("\n[2] DATA SPLITTING")
print("Train:", len(train_data))
print("Test:", len(test_data))

# =====================================================
# 4. GLOBAL AVERAGE BASELINE
# =====================================================

print("\n[3] GLOBAL AVERAGE BASELINE")

global_mean = train_data["rating"].mean()

actual = test_data["rating"].to_numpy()

predicted_baseline = np.full(
    len(test_data),
    global_mean
)

baseline_mae = mean_absolute_error(
    actual,
    predicted_baseline
)

baseline_rmse = np.sqrt(
    mean_squared_error(
        actual,
        predicted_baseline
    )
)

print("Global mean:", round(global_mean, 4))
print("Baseline MAE:", round(baseline_mae, 4))
print("Baseline RMSE:", round(baseline_rmse, 4))

# =====================================================
# 5. DOC KET QUA COLLABORATIVE FILTERING
# =====================================================

print("\n[4] COLLABORATIVE FILTERING")

cf_file = REPORT_DIR / "collaborative_evaluation.csv"

if not cf_file.exists():
    raise FileNotFoundError(
        "Khong tim thay collaborative_evaluation.csv. "
        "Hay chay lai 06_collaborative_filtering.py."
    )

cf_results = pd.read_csv(cf_file)

cf_metrics = dict(
    zip(cf_results["Metric"], cf_results["Value"])
)

cf_mae = float(cf_metrics["MAE"])
cf_rmse = float(cf_metrics["RMSE"])

print("Collaborative Filtering MAE:", round(cf_mae, 4))
print("Collaborative Filtering RMSE:", round(cf_rmse, 4))

# =====================================================
# 6. SO SANH CAC CHI SO
# =====================================================

comparison = pd.DataFrame({
    "Model": [
        "Global Average Baseline",
        "User-Based Collaborative Filtering"
    ],
    "MAE": [
        baseline_mae,
        cf_mae
    ],
    "RMSE": [
        baseline_rmse,
        cf_rmse
    ]
})

print("\n[5] MODEL COMPARISON")
print(
    comparison.to_string(
        index=False,
        formatters={
            "MAE": "{:.4f}".format,
            "RMSE": "{:.4f}".format
        }
    )
)

# =====================================================
# 7. TINH MUC CAI THIEN
# =====================================================

mae_improvement = (
    (baseline_mae - cf_mae) / baseline_mae
) * 100

rmse_improvement = (
    (baseline_rmse - cf_rmse) / baseline_rmse
) * 100

print("\n[6] IMPROVEMENT")

print(
    "MAE improvement:",
    round(mae_improvement, 2),
    "%"
)

print(
    "RMSE improvement:",
    round(rmse_improvement, 2),
    "%"
)

# =====================================================
# 8. LUU BANG SO SANH
# =====================================================

comparison.to_csv(
    REPORT_DIR / "model_comparison.csv",
    index=False,
    encoding="utf-8-sig"
)

improvement = pd.DataFrame({
    "Metric": [
        "MAE improvement (%)",
        "RMSE improvement (%)"
    ],
    "Value": [
        mae_improvement,
        rmse_improvement
    ]
})

improvement.to_csv(
    REPORT_DIR / "model_improvement.csv",
    index=False,
    encoding="utf-8-sig"
)

# =====================================================
# 9. VE BIEU DO MAE
# =====================================================

plt.figure(figsize=(9, 5))

plt.bar(
    comparison["Model"],
    comparison["MAE"]
)

plt.title("MAE Comparison")
plt.xlabel("Model")
plt.ylabel("MAE")
plt.xticks(rotation=10, ha="right")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    FIGURE_DIR / "05_model_mae_comparison.png",
    dpi=300
)

plt.close()

# =====================================================
# 10. VE BIEU DO RMSE
# =====================================================

plt.figure(figsize=(9, 5))

plt.bar(
    comparison["Model"],
    comparison["RMSE"]
)

plt.title("RMSE Comparison")
plt.xlabel("Model")
plt.ylabel("RMSE")
plt.xticks(rotation=10, ha="right")
plt.grid(axis="y", alpha=0.3)
plt.tight_layout()

plt.savefig(
    FIGURE_DIR / "06_model_rmse_comparison.png",
    dpi=300
)

plt.close()

# =====================================================
# 11. BAO CAO KET QUA
# =====================================================

print("\n[7] SAVED FILES")

print("reports/model_comparison.csv")
print("reports/model_improvement.csv")
print("reports/figures/05_model_mae_comparison.png")
print("reports/figures/06_model_rmse_comparison.png")

print("\n" + "=" * 70)
print("HOAN THANH MODEL EVALUATION!")
print("=" * 70)
