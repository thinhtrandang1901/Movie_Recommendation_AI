
from pathlib import Path
import pandas as pd

# =====================================================
# 1. KHAI BAO DUONG DAN
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
REPORT_DIR = BASE_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# =====================================================
# 2. DOC DU LIEU
# =====================================================

movies = pd.read_csv(DATA_DIR / "movies.csv")
ratings = pd.read_csv(DATA_DIR / "ratings.csv")
tags = pd.read_csv(DATA_DIR / "tags.csv")
links = pd.read_csv(DATA_DIR / "links.csv")

print("=" * 60)
print("MOVIE RECOMMENDATION AI - DATA EXPLORATION")
print("=" * 60)

# =====================================================
# 3. KICH THUOC CAC TAP DU LIEU
# =====================================================

print("\n1. KICH THUOC DU LIEU")

for name, df in [
    ("Movies", movies),
    ("Ratings", ratings),
    ("Tags", tags),
    ("Links", links)
]:
    print(f"{name}: {df.shape[0]} dong, {df.shape[1]} cot")

# =====================================================
# 4. KIEU DU LIEU
# =====================================================

print("\n2. KIEU DU LIEU")

for name, df in [
    ("Movies", movies),
    ("Ratings", ratings),
    ("Tags", tags),
    ("Links", links)
]:
    print(f"\n{name}:")
    print(df.dtypes)

# =====================================================
# 5. KIEM TRA GIA TRI THIEU
# =====================================================

print("\n3. GIA TRI THIEU")

for name, df in [
    ("Movies", movies),
    ("Ratings", ratings),
    ("Tags", tags),
    ("Links", links)
]:
    print(f"\n{name}:")
    print(df.isnull().sum())

# =====================================================
# 6. KIEM TRA DU LIEU TRUNG LAP
# =====================================================

print("\n4. DU LIEU TRUNG LAP")

for name, df in [
    ("Movies", movies),
    ("Ratings", ratings),
    ("Tags", tags),
    ("Links", links)
]:
    print(f"{name}: {df.duplicated().sum()}")

# =====================================================
# 7. THONG KE DIEM DANH GIA
# =====================================================

print("\n5. THONG KE DIEM DANH GIA")
print(ratings["rating"].describe())

# =====================================================
# 8. SO LUONG NGUOI DUNG VA PHIM
# =====================================================

print("\n6. SO LUONG NGUOI DUNG VA PHIM")

print("So nguoi dung:", ratings["userId"].nunique())
print("So phim duoc danh gia:", ratings["movieId"].nunique())
print("Tong luot danh gia:", len(ratings))

# =====================================================
# 9. PHAN BO DIEM DANH GIA
# =====================================================

print("\n7. PHAN BO DIEM DANH GIA")

rating_distribution = (
    ratings["rating"]
    .value_counts()
    .sort_index()
)

print(rating_distribution)

# =====================================================
# 10. TOP 10 PHIM DUOC DANH GIA NHIEU NHAT
# =====================================================

print("\n8. TOP 10 PHIM DUOC DANH GIA NHIEU NHAT")

top_movies = (
    ratings.groupby("movieId")
    .agg(
        rating_count=("rating", "count"),
        average_rating=("rating", "mean")
    )
    .reset_index()
    .merge(movies[["movieId", "title"]], on="movieId")
    .sort_values("rating_count", ascending=False)
    .head(10)
)

print(top_movies[
    ["movieId", "rating_count", "average_rating", "title"]
].to_string(index=False))

top_movies.to_csv(
    REPORT_DIR / "top_movies_by_ratings.csv",
    index=False,
    encoding="utf-8-sig"
)

# =====================================================
# 11. THONG KE THE LOAI PHIM
# =====================================================

print("\n9. TOP THE LOAI PHIM")

genre_distribution = (
    movies["genres"]
    .str.split("|")
    .explode()
    .value_counts()
)

print(genre_distribution.head(10))

genre_distribution.rename_axis("genres").reset_index(
    name="movie_count"
).to_csv(
    REPORT_DIR / "genre_distribution.csv",
    index=False,
    encoding="utf-8-sig"
)

# =====================================================
# 12. KET THUC
# =====================================================

print("\n" + "=" * 60)
print("HOAN THANH DATA EXPLORATION!")
print("Ket qua thong ke da duoc luu trong thu muc reports.")
print("=" * 60)
