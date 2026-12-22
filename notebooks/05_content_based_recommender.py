
from pathlib import Path

import pandas as pd
import numpy as np
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

# =====================================================
# 1. KHAI BAO DUONG DAN
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"
ARTIFACT_DIR = BASE_DIR / "artifacts"

REPORT_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = DATA_DIR / "processed_movies.csv"

# =====================================================
# 2. DOC DU LIEU
# =====================================================

print("=" * 65)
print("MOVIE RECOMMENDATION AI - CONTENT-BASED FILTERING")
print("=" * 65)

movies = pd.read_csv(INPUT_FILE)

movies = movies.drop_duplicates(subset=["movieId"]).copy()
movies = movies.dropna(subset=["title", "genres"]).copy()

movies["genres"] = movies["genres"].astype(str)

print("\n[1] THONG TIN DU LIEU")
print("Tong so phim:", len(movies))

# =====================================================
# 3. TIEN XU LY THE LOAI
# =====================================================

# Chuyen chuoi the loai thanh van ban
# Vi du: Action|Adventure|Sci-Fi
# Thanh: Action Adventure Sci-Fi

movies["genres_text"] = movies["genres"].apply(
    lambda x: "" if x == "(no genres listed)"
    else x.replace("|", " ")
)

# =====================================================
# 4. XAY DUNG TF-IDF
# =====================================================

print("\n[2] XAY DUNG TF-IDF")

tfidf = TfidfVectorizer(
    token_pattern=r"(?u)\b[\w-]+\b",
    lowercase=True
)

tfidf_matrix = tfidf.fit_transform(movies["genres_text"])

print("Kich thuoc ma tran TF-IDF:", tfidf_matrix.shape)
print("So dac trung the loai:", len(tfidf.get_feature_names_out()))

# =====================================================
# 5. HUAN LUYEN MO HINH NEAREST NEIGHBORS
# =====================================================

print("\n[3] HUAN LUYEN MO HINH")

knn = NearestNeighbors(
    metric="cosine",
    algorithm="brute",
    n_neighbors=11,
    n_jobs=-1
)

knn.fit(tfidf_matrix)

print("Da huan luyen xong NearestNeighbors.")

# =====================================================
# 6. HAM GOI Y PHIM TUONG TU
# =====================================================

def recommend_similar_movies(movie_title, top_n=10):
    """
    Goi y phim dua tren do tuong dong the loai.

    Parameters
    ----------
    movie_title : str
        Ten phim dau vao.

    top_n : int
        So phim can goi y.
    """

    if not isinstance(top_n, int) or top_n < 1:
        raise ValueError("top_n phai la so nguyen duong.")

    # Tim phim theo ten khong phan biet chu hoa/thuong
    matched = movies[
        movies["title"].str.casefold()
        == movie_title.strip().casefold()
    ]

    if matched.empty:
        matched = movies[
            movies["title"].str.contains(
                movie_title.strip(),
                case=False,
                regex=False
            )
        ]

    if matched.empty:
        print("Khong tim thay phim:", movie_title)
        return pd.DataFrame()

    # Neu co nhieu phim trung mot phan ten
    if len(matched) > 1:
        print("\nCo nhieu phim phu hop:")
        print(matched[["movieId", "title"]].head(10).to_string(index=False))
        print("Hay nhap ten phim day du hon.")
        return pd.DataFrame()

    movie_index = matched.index[0]
    movie_info = movies.loc[movie_index]

    # Tim cac phim gan nhat
    distances, indices = knn.kneighbors(
        tfidf_matrix[movie_index],
        n_neighbors=min(top_n + 1, len(movies))
    )

    recommendations = []

    for distance, index in zip(distances[0], indices[0]):

        # Bo qua chinh phim dau vao
        if index == movie_index:
            continue

        similarity = 1 - distance

        recommendations.append({
            "movieId": movies.iloc[index]["movieId"],
            "title": movies.iloc[index]["title"],
            "genres": movies.iloc[index]["genres"],
            "similarity": similarity
        })

        if len(recommendations) >= top_n:
            break

    result = pd.DataFrame(recommendations)

    print("\nPhim dau vao:", movie_info["title"])
    print("The loai:", movie_info["genres"])

    return result

# =====================================================
# 7. THU NGHIEM MO HINH
# =====================================================

print("\n[4] THU NGHIEM GOI Y")

test_movie = "Toy Story (1995)"

recommendations = recommend_similar_movies(
    movie_title=test_movie,
    top_n=10
)

if not recommendations.empty:
    print("\nTOP 10 PHIM TUONG TU")

    recommendations["similarity"] = (
        recommendations["similarity"].round(4)
    )

    print(recommendations.to_string(index=False))

# =====================================================
# 8. LUU KET QUA THU NGHIEM
# =====================================================

if not recommendations.empty:
    output_file = REPORT_DIR / "content_based_recommendations.csv"

    recommendations.to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nDa luu:", output_file)

# =====================================================
# 9. LUU MO HINH
# =====================================================

model_bundle = {
    "vectorizer": tfidf,
    "model": knn,
    "movies": movies[
        ["movieId", "title", "genres"]
    ].reset_index(drop=True)
}

model_path = ARTIFACT_DIR / "content_based_model.joblib"

joblib.dump(model_bundle, model_path)

print("\n[5] DA LUU MO HINH")
print(model_path)

# =====================================================
# 10. THONG KE MO HINH
# =====================================================

summary = pd.DataFrame({
    "Metric": [
        "Algorithm",
        "Total movies",
        "Number of genre features",
        "Similarity metric",
        "Feature representation"
    ],
    "Value": [
        "Content-Based Filtering",
        len(movies),
        tfidf_matrix.shape[1],
        "Cosine Similarity",
        "TF-IDF"
    ]
})

summary.to_csv(
    REPORT_DIR / "content_based_model_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n[6] HOAN THANH")
print("Da luu content_based_recommendations.csv")
print("Da luu content_based_model_summary.csv")
print("Da luu content_based_model.joblib")

print("\n" + "=" * 65)
print("HOAN THANH CONTENT-BASED RECOMMENDER!")
print("=" * 65)
