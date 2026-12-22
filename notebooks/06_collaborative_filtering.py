
from pathlib import Path

import pandas as pd
import numpy as np
import joblib

from scipy.sparse import csr_matrix
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error

# =====================================================
# 1. KHAI BAO DUONG DAN
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed"
REPORT_DIR = BASE_DIR / "reports"
ARTIFACT_DIR = BASE_DIR / "artifacts"

REPORT_DIR.mkdir(parents=True, exist_ok=True)
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = DATA_DIR / "ratings_with_movies.csv"

RANDOM_STATE = 42
TEST_SIZE = 0.2
K_NEIGHBORS = 20

# =====================================================
# 2. DOC DU LIEU
# =====================================================

print("=" * 70)
print("MOVIE RECOMMENDATION AI - COLLABORATIVE FILTERING")
print("=" * 70)

data = pd.read_csv(INPUT_FILE)

data = data.dropna(
    subset=["userId", "movieId", "rating"]
).copy()

print("\n[1] THONG TIN DU LIEU")
print("Tong luot danh gia:", len(data))
print("So nguoi dung:", data["userId"].nunique())
print("So phim:", data["movieId"].nunique())

# =====================================================
# 3. CHIA TRAIN VA TEST
# =====================================================

print("\n[2] CHIA TAP DU LIEU")

train_data, test_data = train_test_split(
    data,
    test_size=TEST_SIZE,
    random_state=RANDOM_STATE
)

print("Train:", len(train_data))
print("Test:", len(test_data))

# =====================================================
# 4. TAO MA TRAN DANH GIA
# =====================================================

print("\n[3] TAO MA TRAN USER-ITEM")

# Su dung danh sach user/movie cua toan bo du lieu
# de dam bao co the tra cuu ca cac user/movie trong test.

user_ids = sorted(data["userId"].unique())
movie_ids = sorted(data["movieId"].unique())

user_to_index = {
    user_id: index
    for index, user_id in enumerate(user_ids)
}

movie_to_index = {
    movie_id: index
    for index, movie_id in enumerate(movie_ids)
}

# Tinh diem trung binh cua tung user tren tap train
user_means = train_data.groupby("userId")["rating"].mean()

global_mean = train_data["rating"].mean()

# Chuan hoa diem theo trung binh cua tung user
train_centered = train_data["rating"].to_numpy() - (
    train_data["userId"].map(user_means).to_numpy()
)

row_indices = train_data["userId"].map(user_to_index).to_numpy()
col_indices = train_data["movieId"].map(movie_to_index).to_numpy()

# Ma tran sparse, chi luu cac gia tri da danh gia
user_item_matrix = csr_matrix(
    (
        train_centered,
        (row_indices, col_indices)
    ),
    shape=(len(user_ids), len(movie_ids))
)

print("Kich thuoc ma tran:", user_item_matrix.shape)
print("So nguoi dung:", len(user_ids))
print("So phim:", len(movie_ids))

# =====================================================
# 5. TINH DO TUONG DONG GIUA NGUOI DUNG
# =====================================================

print("\n[4] TINH COSINE SIMILARITY")

similarity_matrix = cosine_similarity(
    user_item_matrix,
    dense_output=True
)

# Khong tinh nguoi dung voi chinh minh
np.fill_diagonal(similarity_matrix, 0)

print("Kich thuoc ma tran similarity:", similarity_matrix.shape)
print("Da tinh do tuong dong giua nguoi dung.")

# =====================================================
# 6. TAO MA TRAN DIEM GOC
# =====================================================

# Ma tran nay luu diem rating goc tren tap train.
# NaN nghia la user chua danh gia phim.

rating_matrix = train_data.pivot_table(
    index="userId",
    columns="movieId",
    values="rating",
    aggfunc="mean"
).reindex(
    index=user_ids,
    columns=movie_ids
)

rating_values = rating_matrix.to_numpy()

# =====================================================
# 7. HAM DU DOAN DIEM DANH GIA
# =====================================================

def predict_rating(user_id, movie_id, k=K_NEIGHBORS):
    """
    Du doan diem danh gia cua user doi voi movie.

    Su dung trung binh cua user va sai lech danh gia
    cua cac user lang gieng tuong dong.
    """

    if user_id not in user_to_index:
        return global_mean

    if movie_id not in movie_to_index:
        return global_mean

    user_idx = user_to_index[user_id]
    movie_idx = movie_to_index[movie_id]

    user_mean = user_means.get(user_id, global_mean)

    similarities = similarity_matrix[user_idx].copy()

    # Chi lay user co danh gia phim nay
    rated_mask = ~np.isnan(rating_values[:, movie_idx])

    # Loai chinh user dang duoc du doan
    rated_mask[user_idx] = False

    # Chi su dung do tuong dong duong
    rated_mask &= similarities > 0

    neighbor_indices = np.where(rated_mask)[0]

    if len(neighbor_indices) == 0:
        return float(user_mean)

    # Sap xep theo do tuong dong giam dan
    sorted_indices = neighbor_indices[
        np.argsort(similarities[neighbor_indices])[::-1]
    ]

    top_indices = sorted_indices[:k]

    top_similarities = similarities[top_indices]

    neighbor_ratings = rating_values[
        top_indices,
        movie_idx
    ]

    neighbor_user_ids = [
        user_ids[index]
        for index in top_indices
    ]

    neighbor_means = np.array([
        user_means.get(uid, global_mean)
        for uid in neighbor_user_ids
    ])

    # Tinh sai lech so voi diem trung binh cua tung user
    deviations = neighbor_ratings - neighbor_means

    denominator = np.sum(np.abs(top_similarities))

    if denominator == 0:
        return float(user_mean)

    prediction = user_mean + np.sum(
        top_similarities * deviations
    ) / denominator

    # Gioi han diem du doan trong khoang 0.5 den 5
    return float(np.clip(prediction, 0.5, 5.0))


# =====================================================
# 8. DANH GIA MO HINH
# =====================================================

print("\n[5] DANH GIA MO HINH")

actual_ratings = []
predicted_ratings = []

for row in test_data.itertuples(index=False):

    prediction = predict_rating(
        row.userId,
        row.movieId
    )

    actual_ratings.append(row.rating)
    predicted_ratings.append(prediction)

mae = mean_absolute_error(
    actual_ratings,
    predicted_ratings
)

rmse = np.sqrt(
    mean_squared_error(
        actual_ratings,
        predicted_ratings
    )
)

print("MAE:", round(mae, 4))
print("RMSE:", round(rmse, 4))

# =====================================================
# 9. HAM GOI Y PHIM CHO NGUOI DUNG
# =====================================================

def recommend_movies(user_id, top_n=10, k=K_NEIGHBORS):
    """
    Goi y phim cho user dua tren cac user tuong dong.

    Khong de xuat phim user da danh gia tren tap train.
    """

    if user_id not in user_to_index:
        print("Khong tim thay user:", user_id)
        return pd.DataFrame()

    user_idx = user_to_index[user_id]

    similarities = similarity_matrix[user_idx].copy()

    # Chi lay user co do tuong dong duong
    neighbor_indices = np.where(similarities > 0)[0]

    if len(neighbor_indices) == 0:
        print("Khong tim thay user tuong dong.")
        return pd.DataFrame()

    sorted_indices = neighbor_indices[
        np.argsort(similarities[neighbor_indices])[::-1]
    ]

    top_neighbors = sorted_indices[:k]

    # Tap phim user da danh gia tren train
    rated_movies = set(
        train_data.loc[
            train_data["userId"] == user_id,
            "movieId"
        ]
    )

    # Cac phim duoc danh gia boi nhom user lang gieng
    candidate_indices = set()

    for neighbor_idx in top_neighbors:
        rated_by_neighbor = np.where(
            ~np.isnan(rating_values[neighbor_idx])
        )[0]

        candidate_indices.update(rated_by_neighbor.tolist())

    candidate_movie_ids = [
        movie_ids[index]
        for index in candidate_indices
        if movie_ids[index] not in rated_movies
    ]

    recommendations = []

    for movie_id in candidate_movie_ids:

        predicted = predict_rating(
            user_id,
            movie_id,
            k=k
        )

        recommendations.append({
            "movieId": movie_id,
            "predicted_rating": predicted
        })

    if not recommendations:
        return pd.DataFrame()

    result = pd.DataFrame(recommendations)

    result = result.merge(
        data[["movieId", "title", "genres"]].drop_duplicates(
            subset=["movieId"]
        ),
        on="movieId",
        how="left"
    )

    result = result.sort_values(
        "predicted_rating",
        ascending=False
    ).head(top_n)

    result["predicted_rating"] = result[
        "predicted_rating"
    ].round(4)

    return result[
        ["movieId", "title", "genres", "predicted_rating"]
    ].reset_index(drop=True)


# =====================================================
# 10. THU NGHIEM GOI Y
# =====================================================

print("\n[6] THU NGHIEM GOI Y")

test_user_id = 1

recommendations = recommend_movies(
    user_id=test_user_id,
    top_n=10
)

print("User ID:", test_user_id)
print("\nTOP 10 PHIM DUOC GOI Y")

if not recommendations.empty:
    print(recommendations.to_string(index=False))
else:
    print("Khong co ket qua goi y.")

# =====================================================
# 11. LUU KET QUA
# =====================================================

if not recommendations.empty:

    recommendations.to_csv(
        REPORT_DIR / "collaborative_recommendations.csv",
        index=False,
        encoding="utf-8-sig"
    )

# Luu ket qua danh gia
evaluation = pd.DataFrame({
    "Metric": ["MAE", "RMSE"],
    "Value": [mae, rmse]
})

evaluation.to_csv(
    REPORT_DIR / "collaborative_evaluation.csv",
    index=False,
    encoding="utf-8-sig"
)

# =====================================================
# 12. LUU MO HINH
# =====================================================

model_bundle = {
    "user_ids": user_ids,
    "movie_ids": movie_ids,
    "user_to_index": user_to_index,
    "movie_to_index": movie_to_index,
    "user_means": user_means.to_dict(),
    "global_mean": global_mean,
    "similarity_matrix": similarity_matrix,
    "rating_matrix": rating_values,
    "k_neighbors": K_NEIGHBORS
}

model_path = ARTIFACT_DIR / "collaborative_model.joblib"

joblib.dump(model_bundle, model_path)

# =====================================================
# 13. LUU BAO CAO MO HINH
# =====================================================

summary = pd.DataFrame({
    "Parameter": [
        "Algorithm",
        "Similarity",
        "Number of users",
        "Number of movies",
        "Train size",
        "Test size",
        "K neighbors",
        "MAE",
        "RMSE"
    ],
    "Value": [
        "User-Based Collaborative Filtering",
        "Cosine Similarity",
        len(user_ids),
        len(movie_ids),
        len(train_data),
        len(test_data),
        K_NEIGHBORS,
        mae,
        rmse
    ]
})

summary.to_csv(
    REPORT_DIR / "collaborative_model_summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n[7] CAC FILE DA LUU")
print("1. reports/collaborative_recommendations.csv")
print("2. reports/collaborative_evaluation.csv")
print("3. reports/collaborative_model_summary.csv")
print("4. artifacts/collaborative_model.joblib")

print("\n" + "=" * 70)
print("HOAN THANH COLLABORATIVE FILTERING!")
print("=" * 70)
