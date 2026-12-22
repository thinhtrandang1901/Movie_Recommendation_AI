
from pathlib import Path
import pandas as pd

# =====================================================
# 1. KHAI BAO DUONG DAN
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

# =====================================================
# 2. DOC DU LIEU
# =====================================================

print("=" * 65)
print("MOVIE RECOMMENDATION AI - DATA PREPROCESSING")
print("=" * 65)

movies = pd.read_csv(DATA_DIR / "movies.csv")
ratings = pd.read_csv(DATA_DIR / "ratings.csv")
tags = pd.read_csv(DATA_DIR / "tags.csv")

print("\n[1] KICH THUOC DU LIEU BAN DAU")
print("Movies:", movies.shape)
print("Ratings:", ratings.shape)
print("Tags:", tags.shape)

# =====================================================
# 3. KIEM TRA VA LAM SACH
# =====================================================

print("\n[2] KIEM TRA DU LIEU")

print("So dong trung lap trong movies:", movies.duplicated().sum())
print("So dong trung lap trong ratings:", ratings.duplicated().sum())

movies = movies.drop_duplicates(subset=["movieId"])
ratings = ratings.drop_duplicates()

movies = movies.dropna(subset=["movieId", "title", "genres"])
ratings = ratings.dropna(subset=["userId", "movieId", "rating"])

# =====================================================
# 4. CHUAN HOA KIEU DU LIEU
# =====================================================

movies["movieId"] = movies["movieId"].astype(int)

ratings["userId"] = ratings["userId"].astype(int)
ratings["movieId"] = ratings["movieId"].astype(int)
ratings["rating"] = ratings["rating"].astype(float)

# Chuyen timestamp sang datetime
ratings["datetime"] = pd.to_datetime(
    ratings["timestamp"],
    unit="s"
)

# =====================================================
# 5. KET HOP DU LIEU
# =====================================================

print("\n[3] KET HOP MOVIES VA RATINGS")

data = pd.merge(
    ratings,
    movies,
    on="movieId",
    how="inner"
)

print("Kich thuoc sau khi ket hop:", data.shape)

# =====================================================
# 6. TAO CAC DAC TRUNG BO SUNG
# =====================================================

# Tach nam phat hanh tu ten phim
data["year"] = pd.to_numeric(
    data["title"].str.extract(r"\((\d{4})\)$")[0],
    errors="coerce"
)

# So luong the loai cua phim
data["genre_count"] = data["genres"].apply(
    lambda x: 0 if x == "(no genres listed)" else len(x.split("|"))
)

# =====================================================
# 7. KIEM TRA SAU TIEN XU LY
# =====================================================

print("\n[4] THONG KE SAU TIEN XU LY")

print("Tong so dong:", len(data))
print("So nguoi dung:", data["userId"].nunique())
print("So phim:", data["movieId"].nunique())
print("Tong luot danh gia:", data["rating"].count())

print("\nThong ke diem danh gia:")
print(data["rating"].describe())

print("\nSo gia tri thieu:")
print(data.isnull().sum())

# =====================================================
# 8. LUU DU LIEU DA XU LY
# =====================================================

output_path = PROCESSED_DIR / "ratings_with_movies.csv"

data.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

# Luu danh sach phim rieng
movie_output = PROCESSED_DIR / "processed_movies.csv"

movies.to_csv(
    movie_output,
    index=False,
    encoding="utf-8-sig"
)

# Luu lich su danh gia rieng
rating_output = PROCESSED_DIR / "processed_ratings.csv"

ratings.to_csv(
    rating_output,
    index=False,
    encoding="utf-8-sig"
)

# =====================================================
# 9. BAO CAO KET QUA
# =====================================================

summary = pd.DataFrame({
    "Metric": [
        "Total ratings",
        "Unique users",
        "Unique movies",
        "Average rating",
        "Minimum rating",
        "Maximum rating"
    ],
    "Value": [
        len(data),
        data["userId"].nunique(),
        data["movieId"].nunique(),
        data["rating"].mean(),
        data["rating"].min(),
        data["rating"].max()
    ]
})

summary.to_csv(
    REPORT_DIR / "preprocessing_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n[5] CAC FILE DA TAO")
print("1.", output_path)
print("2.", movie_output)
print("3.", rating_output)
print("4.", REPORT_DIR / "preprocessing_summary.csv")

print("\n" + "=" * 65)
print("HOAN THANH TIEN XU LY DU LIEU!")
print("=" * 65)
