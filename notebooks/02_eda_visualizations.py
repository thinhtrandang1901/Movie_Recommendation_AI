
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pathlib import Path

# =====================================================
# 1. DUONG DAN
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
REPORT_DIR = BASE_DIR / "reports" / "figures"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

# =====================================================
# 2. DOC DU LIEU
# =====================================================

movies = pd.read_csv(DATA_DIR / "movies.csv")
ratings = pd.read_csv(DATA_DIR / "ratings.csv")

sns.set_theme(style="whitegrid")

# =====================================================
# 3. BIEU DO 1: PHAN PHOI DIEM DANH GIA
# =====================================================

plt.figure(figsize=(10, 6))

sns.countplot(
    data=ratings,
    x="rating",
    color="steelblue",
    order=sorted(ratings["rating"].unique())
)

plt.title("Distribution of Movie Ratings")
plt.xlabel("Rating")
plt.ylabel("Number of Ratings")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "01_rating_distribution.png",
    dpi=300
)

plt.close()

# =====================================================
# 4. BIEU DO 2: TOP 10 THE LOAI PHIM
# =====================================================

genre_counts = (
    movies["genres"]
    .str.split("|")
    .explode()
)

genre_counts = genre_counts[
    genre_counts != "(no genres listed)"
].value_counts().head(10)

plt.figure(figsize=(10, 6))

sns.barplot(
    x=genre_counts.values,
    y=genre_counts.index,
    color="teal"
)

plt.title("Top 10 Movie Genres")
plt.xlabel("Number of Movies")
plt.ylabel("Genre")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "02_top_genres.png",
    dpi=300
)

plt.close()

# =====================================================
# 5. BIEU DO 3: TOP 10 PHIM DUOC DANH GIA NHIEU NHAT
# =====================================================

movie_counts = ratings.groupby("movieId").size()

top_movie_ids = movie_counts.nlargest(10).index

top_movies = (
    ratings[ratings["movieId"].isin(top_movie_ids)]
    .groupby("movieId")
    .size()
    .reset_index(name="rating_count")
    .merge(movies[["movieId", "title"]], on="movieId")
    .sort_values("rating_count", ascending=True)
)

plt.figure(figsize=(12, 7))

sns.barplot(
    data=top_movies,
    x="rating_count",
    y="title",
    color="cornflowerblue"
)

plt.title("Top 10 Most Rated Movies")
plt.xlabel("Number of Ratings")
plt.ylabel("Movie")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "03_top_rated_movies.png",
    dpi=300
)

plt.close()

# =====================================================
# 6. BIEU DO 4: PHAN PHOI SO LUOT DANH GIA MOI NGUOI
# =====================================================

user_counts = ratings.groupby("userId").size()

plt.figure(figsize=(10, 6))

sns.histplot(
    user_counts,
    bins=30,
    color="darkcyan",
    kde=True
)

plt.title("Distribution of Ratings per User")
plt.xlabel("Number of Ratings")
plt.ylabel("Number of Users")
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "04_ratings_per_user.png",
    dpi=300
)

plt.close()

# =====================================================
# 7. KET THUC
# =====================================================

print("=" * 55)
print("HOAN THANH TRUC QUAN HOA DU LIEU")
print("=" * 55)

for file in sorted(REPORT_DIR.glob("*.png")):
    print("Da tao:", file.name)

print("\nThu muc luu bieu do:", REPORT_DIR)
