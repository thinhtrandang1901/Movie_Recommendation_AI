
from pathlib import Path
import pandas as pd
import numpy as np

# =====================================================
# 1. KHAI BAO DUONG DAN
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = DATA_DIR / "ratings_with_movies.csv"

# =====================================================
# 2. DOC DU LIEU
# =====================================================

print("=" * 65)
print("MOVIE RECOMMENDATION AI - POPULARITY-BASED MODEL")
print("=" * 65)

data = pd.read_csv(INPUT_FILE)

print("\n[1] THONG TIN DU LIEU")
print("Tong so luot danh gia:", len(data))
print("So nguoi dung:", data["userId"].nunique())
print("So phim:", data["movieId"].nunique())

# =====================================================
# 3. TINH TOAN THONG KE THEO PHIM
# =====================================================

print("\n[2] TINH TOAN MUC DO PHO BIEN")

movie_stats = data.groupby(
    ["movieId", "title", "genres"],
    as_index=False
).agg(
    rating_count=("rating", "count"),
    average_rating=("rating", "mean")
)

# =====================================================
# 4. TINH DIEM POPULARITY
# =====================================================

# Trung binh diem danh gia cua toan bo du lieu
C = data["rating"].mean()

# Nguong so luot danh gia toi thieu
# Su dung phan vi 60% cua rating_count
m = movie_stats["rating_count"].quantile(0.60)

# Cong thuc Bayesian Weighted Rating
movie_stats["weighted_score"] = (
    (movie_stats["rating_count"] /
     (movie_stats["rating_count"] + m))
    * movie_stats["average_rating"]
    +
    (m /
     (movie_stats["rating_count"] + m))
    * C
)

print("Diem trung binh toan bo:", round(C, 4))
print("Nguong danh gia toi thieu:", round(m, 2))

# =====================================================
# 5. XEP HANG PHIM
# =====================================================

movie_stats = movie_stats.sort_values(
    by=["weighted_score", "rating_count"],
    ascending=[False, False]
).reset_index(drop=True)

movie_stats["rank"] = np.arange(1, len(movie_stats) + 1)

# =====================================================
# 6. LAY TOP 20 PHIM
# =====================================================

top_movies = movie_stats.head(20).copy()

print("\n[3] TOP 20 PHIM DUOC GOI Y")

display_columns = [
    "rank",
    "title",
    "genres",
    "rating_count",
    "average_rating",
    "weighted_score"
]

print(
    top_movies[display_columns].to_string(
        index=False,
        formatters={
            "average_rating": "{:.3f}".format,
            "weighted_score": "{:.3f}".format
        }
    )
)

# =====================================================
# 7. HAM GOI Y PHIM
# =====================================================

def recommend_popular_movies(top_n=10, min_ratings=None):
    """
    Goi y phim pho bien dua tren Weighted Rating.

    Parameters
    ----------
    top_n : int
        So luong phim can goi y.

    min_ratings : int or None
        So luot danh gia toi thieu.
        Neu None, su dung nguong Bayesian m.
    """

    if min_ratings is None:
        min_ratings = m

    result = movie_stats[
        movie_stats["rating_count"] >= min_ratings
    ].head(top_n)

    return result[display_columns].reset_index(drop=True)


# =====================================================
# 8. THU NGHIEM HAM GOI Y
# =====================================================

print("\n[4] KET QUA GOI Y TOP 10")

recommendations = recommend_popular_movies(top_n=10)

print(
    recommendations.to_string(
        index=False,
        formatters={
            "average_rating": "{:.3f}".format,
            "weighted_score": "{:.3f}".format
        }
    )
)

# =====================================================
# 9. LUU KET QUA
# =====================================================

all_output = REPORT_DIR / "popularity_all_movies.csv"
top_output = REPORT_DIR / "popularity_top20.csv"

movie_stats.to_csv(
    all_output,
    index=False,
    encoding="utf-8-sig"
)

top_movies.to_csv(
    top_output,
    index=False,
    encoding="utf-8-sig"
)

# =====================================================
# 10. LUU THONG SO MO HINH
# =====================================================

model_summary = pd.DataFrame({
    "Parameter": [
        "Algorithm",
        "Total movies",
        "Global average rating",
        "Minimum rating threshold",
        "Recommended movies"
    ],
    "Value": [
        "Popularity-Based with Bayesian Weighted Rating",
        len(movie_stats),
        C,
        m,
        len(top_movies)
    ]
})

model_summary.to_csv(
    REPORT_DIR / "popularity_model_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n[5] FILE DA LUU")
print(all_output)
print(top_output)
print(REPORT_DIR / "popularity_model_summary.csv")

print("\n" + "=" * 65)
print("HOAN THANH POPULARITY-BASED RECOMMENDER!")
print("=" * 65)
