
# ============================================================
# MOVIE RECOMMENDATION AI
# HỆ THỐNG GỢI Ý PHIM THÔNG MINH
# Framework: Streamlit
# Giao diện: Premium Dark Cinema
# ============================================================

from pathlib import Path
import html
import joblib
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns

from tmdb import search_movie_poster
from auth_ui import render_auth_gate
# ============================================================
# 1. CẤU HÌNH ĐƯỜNG DẪN
# ============================================================

ROOT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = ROOT_DIR / "data" / "processed"
ARTIFACT_DIR = ROOT_DIR / "artifacts"
REPORT_DIR = ROOT_DIR / "reports"
FIGURE_DIR = REPORT_DIR / "figures"

MOVIES_PATH = DATA_DIR / "processed_movies.csv"
RATINGS_PATH = DATA_DIR / "processed_ratings.csv"
RATINGS_WITH_MOVIES_PATH = DATA_DIR / "ratings_with_movies.csv"

CONTENT_MODEL_PATH = ARTIFACT_DIR / "content_based_model.joblib"
COLLAB_MODEL_PATH = ARTIFACT_DIR / "collaborative_model.joblib"


# ============================================================
# 2. CẤU HÌNH TRANG
# ============================================================

st.set_page_config(
    page_title="Movie Recommendation AI",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 3. CSS - PREMIUM DARK CINEMA
# ============================================================

st.markdown("""
<style>


@import url('https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@300;400;500;600;700;800&display=swap');

:root {
    --bg: #080D1A;
    --surface: #111B2E;
    --surface-2: #17253C;
    --border: rgba(148, 163, 184, 0.15);
    --text: #F1F5F9;
    --muted: #94A3B8;
    --cyan: #38BDF8;
    --purple: #8B5CF6;
}

/* ===== GLOBAL ===== */

html, body, [class*="css"] {
    font-family: 'Be Vietnam Pro', sans-serif;
}

.stApp {
    background:
        radial-gradient(
            circle at 80% 0%,
            rgba(91, 60, 160, 0.13),
            transparent 35%
        ),
        var(--bg);
    color: var(--text);
}

.main .block-container {
    max-width: 1450px;
    padding-top: 2.2rem;
    padding-bottom: 3rem;
}

/* Ẩn header mặc định màu trắng */

header[data-testid="stHeader"] {
    background: rgba(8, 13, 26, 0.98);
}

[data-testid="stToolbar"] {
    background: transparent;
}

/* ===== SIDEBAR ===== */

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #111B30 0%,
        #0B1220 100%
    );
    border-right: 1px solid var(--border);
}

section[data-testid="stSidebar"] > div {
    padding-top: 2rem;
}

section[data-testid="stSidebar"] * {
    color: #E2E8F0;
}

.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 25px;
    font-weight: 850;
    letter-spacing: -0.8px;
}

.brand-svg {
    width: 42px;
    height: 42px;
    flex-shrink: 0;
    filter: drop-shadow(0 0 6px rgba(167,139,250,.7))
            drop-shadow(0 0 13px rgba(34,211,238,.4));
    transition: transform .3s ease, filter .3s ease;
}

.sidebar-brand:hover .brand-svg {
    transform: scale(1.08) rotate(-4deg);
}

.sidebar-brand span {
    background: linear-gradient(100deg, #F472B6, #A78BFA, #22D3EE);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
}

.sidebar-subtitle {
    color: #94A3B8;
    font-size: 10px;
    letter-spacing: 1.5px;
    font-weight: 700;
    margin-top: 7px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] {
    gap: 7px;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label {
    background: rgba(255,255,255,0.025);
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 10px 12px;
    transition: all 0.2s ease;
}

section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(56,189,248,0.10);
    border-color: rgba(56,189,248,0.25);
}

/* Ẩn nút radio mặc định */

section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
    display: none;
}

/* ===== TYPOGRAPHY ===== */

h1, h2, h3, h4 {
    color: #F8FAFC !important;
    letter-spacing: -0.5px;
}

p {
    color: #CBD5E1;
    line-height: 1.75;
}

.main-title {
    font-size: clamp(30px, 4vw, 43px);
    font-weight: 800;
    color: #F8FAFC;
    letter-spacing: -1.5px;
    line-height: 1.25;
    margin-bottom: 10px;
}

.subtitle {
    color: #94A3B8;
    font-size: 14px;
    margin-bottom: 28px;
}

.section-title {
    font-size: 23px;
    font-weight: 800;
    color: #F8FAFC;
    margin-top: 32px;
    margin-bottom: 17px;
}

/* ===== HERO ===== */

.hero {
    position: relative;
    overflow: hidden;
    background:
        radial-gradient(
            circle at 85% 20%,
            rgba(139,92,246,0.35),
            transparent 35%
        ),
        linear-gradient(
            120deg,
            #17243C 0%,
            #182C4A 55%,
            #12334B 100%
        );
    border: 1px solid rgba(129,140,248,0.22);
    border-radius: 22px;
    padding: 38px 36px;
    margin-bottom: 25px;
}

.hero-label {
    display: inline-block;
    background: rgba(56,189,248,0.13);
    border: 1px solid rgba(56,189,248,0.3);
    color: #7DD3FC;
    border-radius: 30px;
    padding: 6px 13px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1px;
    margin-bottom: 18px;
}

.hero-title {
    font-size: clamp(28px, 4vw, 42px);
    font-weight: 800;
    color: white;
    line-height: 1.3;
    letter-spacing: -1px;
    margin-bottom: 12px;
}

.hero-description {
    font-size: 14px;
    color: #CBD5E1;
    max-width: 650px;
    line-height: 1.8;
}

.hero-decoration {
    font-size: 75px;
    text-align: center;
    opacity: 0.9;
}

/* ===== METRIC CARDS ===== */

.metric-card {
    background: linear-gradient(
        145deg,
        #172740,
        #101B2E
    );
    border: 1px solid rgba(96,165,250,0.20);
    border-radius: 16px;
    padding: 20px;
    min-height: 120px;
    transition: all 0.25s ease;
}

.metric-card:hover {
    transform: translateY(-4px);
    border-color: rgba(56,189,248,0.5);
    box-shadow: 0 12px 28px rgba(0,0,0,0.2);
}

.metric-label {
    color: #94A3B8;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.8px;
    margin-bottom: 12px;
}

.metric-value {
    color: #38BDF8;
    font-size: 27px;
    font-weight: 800;
}

/* ===== FEATURE CARDS ===== */

.feature-card {
    background: linear-gradient(
        145deg,
        #15243A,
        #101B2E
    );
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 22px;
    min-height: 160px;
    transition: all 0.25s ease;
    margin-bottom: 12px;
}

.feature-card:hover {
    border-color: rgba(139,92,246,0.5);
    transform: translateY(-3px);
}

.feature-icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 54px;
    height: 54px;
    min-height: 54px;
    margin-bottom: 16px;
    border-radius: 16px;
    background: linear-gradient(
        145deg,
        rgba(255,255,255,.10),
        rgba(255,255,255,.025)
    );
    border: 1px solid rgba(255,255,255,.10);
    transition: all .3s ease;
}

.feature-svg {
    width: 31px;
    height: 31px;
    fill: none;
    stroke-width: 1.8;
    stroke-linecap: round;
    stroke-linejoin: round;
    transition: all .3s ease;
}

.popular-svg {
    stroke: #FBBF24;
    filter: drop-shadow(0 0 7px rgba(251,146,60,.65));
}
.feature-icon:has(.popular-svg) {
    background: linear-gradient(145deg, rgba(249,115,22,.23), rgba(250,204,21,.08));
    border-color: rgba(251,146,60,.35);
}

.similar-svg {
    stroke: #A78BFA;
    filter: drop-shadow(0 0 7px rgba(139,92,246,.7));
}
.feature-icon:has(.similar-svg) {
    background: linear-gradient(145deg, rgba(139,92,246,.24), rgba(59,130,246,.08));
    border-color: rgba(167,139,250,.35);
}

.personal-svg {
    stroke: #22D3EE;
    filter: drop-shadow(0 0 7px rgba(34,211,238,.7));
}
.feature-icon:has(.personal-svg) {
    background: linear-gradient(145deg, rgba(6,182,212,.23), rgba(20,184,166,.08));
    border-color: rgba(34,211,238,.35);
}

.analytics-svg {
    stroke: #4ADE80;
    filter: drop-shadow(0 0 7px rgba(74,222,128,.7));
}
.feature-icon:has(.analytics-svg) {
    background: linear-gradient(145deg, rgba(34,197,94,.23), rgba(20,184,166,.08));
    border-color: rgba(74,222,128,.35);
}

.feature-card {
    border: 1px solid rgba(148,163,184,.15);
    border-radius: 18px;
    padding: 22px;
    background: linear-gradient(
        145deg,
        rgba(25,32,53,.96),
        rgba(12,17,30,.98)
    );
    transition: transform .25s ease, border-color .25s ease, box-shadow .25s ease;
}

.feature-card:hover {
    transform: translateY(-5px);
    border-color: rgba(139,92,246,.55);
    box-shadow: 0 12px 32px rgba(99,102,241,.16);
}

.feature-card:hover .feature-svg {
    transform: scale(1.12);
}

.feature-title {
    color: #F8FAFC;
    font-size: 17px;
    font-weight: 800;
    margin-bottom: 9px;
}

.feature-description {
    color: #A1AFC2;
    font-size: 12px;
    line-height: 1.8;
}
.title-accent {
    color: #38BDF8;
    font-size: 1.15em;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border: 1px solid transparent;
    transition: all .2s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    border-color: rgba(56,189,248,.28);
    background: rgba(56,189,248,.08);
}
</style>

""", unsafe_allow_html=True)


# ============================================================
# 4. ĐỌC DỮ LIỆU VÀ MÔ HÌNH
# ============================================================

# XAC THUC TAI KHOAN TRUOC KHI VAO UNG DUNG
render_auth_gate()


@st.cache_data
def load_data():

    movies = pd.read_csv(MOVIES_PATH)
    ratings = pd.read_csv(RATINGS_PATH)

    if RATINGS_WITH_MOVIES_PATH.exists():
        full_data = pd.read_csv(RATINGS_WITH_MOVIES_PATH)
    else:
        full_data = ratings.merge(
            movies,
            on="movieId",
            how="left"
        )

    return movies, ratings, full_data


@st.cache_resource
def load_models():

    content_model = joblib.load(CONTENT_MODEL_PATH)
    collaborative_model = joblib.load(COLLAB_MODEL_PATH)

    return content_model, collaborative_model


try:

    movies, ratings, full_data = load_data()

    content_bundle, collab_bundle = load_models()

except Exception as error:

    st.error("Không thể tải dữ liệu hoặc mô hình.")
    st.exception(error)
    st.stop()



# ============================================================
# 5. HÀM HỖ TRỢ
# ============================================================

def format_number(value):
    return f"{value:,.0f}".replace(",", ".")


def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def get_movie_title(movie_id):
    result = movies[movies["movieId"] == movie_id]

    if result.empty:
        return "Không rõ tên phim"

    return result.iloc[0]["title"]


def load_report(filename):
    """
    Đọc báo cáo CSV từ thư mục reports.
    Trả về DataFrame rỗng nếu file chưa tồn tại.
    """
    path = REPORT_DIR / filename

    if not path.exists():
        return pd.DataFrame()

    try:
        return pd.read_csv(path)
    except Exception as error:
        st.warning(f"Không thể đọc báo cáo {filename}: {error}")
        return pd.DataFrame()


def show_movie_cards(
    data,
    score_column=None,
    score_label="Điểm dự đoán",
    score_suffix="/5"
):
    """
    Hiển thị danh sách phim dưới dạng poster cards.
    Poster được lấy từ TMDB.
    """

    if data is None or data.empty:
        st.info("Chưa tìm thấy phim phù hợp.")
        return

    movies_per_row = 5

    for start in range(0, len(data), movies_per_row):

        row_data = data.iloc[start:start + movies_per_row]
        columns = st.columns(movies_per_row)

        for col, (_, movie) in zip(columns, row_data.iterrows()):

            with col:

                movie_title = str(
                    movie.get("title", "Không rõ tên")
                )

                genres = str(
                    movie.get("genres", "Chưa cập nhật")
                )

                # -------------------------------
                # POSTER TỪ TMDB
                # -------------------------------

                poster_url = search_movie_poster(movie_title)

                if poster_url:
                    st.image(
                        poster_url,
                        width="stretch"
                    )
                else:
                    st.markdown(
                        """
                        <div style="
                            height:260px;
                            background:linear-gradient(
                                145deg,#17263c,#263b55
                            );
                            border-radius:12px;
                            display:flex;
                            align-items:center;
                            justify-content:center;
                            color:#aab7c8;
                            text-align:center;
                            padding:12px;
                            margin-bottom:8px;
                        ">
                            <div>
                                <div style="font-size:35px;">🎬</div>
                                <div>Chưa có poster</div>
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                # -------------------------------
                # TÊN PHIM
                # -------------------------------

                safe_title = html.escape(movie_title)

                st.markdown(
                    f"""
                    <div class="movie-card">
                        <div class="movie-title">
                            {safe_title}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                # -------------------------------
                # THỂ LOẠI
                # -------------------------------

                safe_genres = html.escape(genres)

                st.markdown(
                    f"""
                    <div class="movie-info">
                        Thể loại: {safe_genres}
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                # -------------------------------
                # ĐIỂM SỐ
                # -------------------------------

                if (
                    score_column
                    and score_column in movie.index
                ):
                    try:
                        score_value = float(movie[score_column])

                        if pd.notna(score_value):

                            st.markdown(
                                f"""
                                <div class="movie-score">
                                    {html.escape(score_label)}:
                                    {score_value:.2f}
                                    {html.escape(score_suffix)}
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                    except (ValueError, TypeError):
                        pass

# ============================================================
# 6. CONTENT-BASED RECOMMENDATION
# ============================================================

def recommend_similar_movies(movie_title, top_n=10):

    model = content_bundle["model"]
    model_movies = content_bundle["movies"]

    matched = model_movies[
        model_movies["title"].str.casefold()
        == movie_title.strip().casefold()
    ]

    if matched.empty:

        matched = model_movies[
            model_movies["title"].str.contains(
                movie_title.strip(),
                case=False,
                regex=False,
                na=False
            )
        ]

    if len(matched) != 1:
        return pd.DataFrame()

    movie_index = matched.index[0]

    tfidf_matrix = model._fit_X

    distances, indices = model.kneighbors(
        tfidf_matrix[movie_index],
        n_neighbors=min(top_n + 1, len(model_movies))
    )

    recommendations = []

    for distance, index in zip(distances[0], indices[0]):

        if index == movie_index:
            continue

        recommendations.append({
            "movieId": model_movies.iloc[index]["movieId"],
            "title": model_movies.iloc[index]["title"],
            "genres": model_movies.iloc[index]["genres"],
            "similarity": float(1 - distance)
        })

        if len(recommendations) >= top_n:
            break

    return pd.DataFrame(recommendations)


# ============================================================
# 7. COLLABORATIVE FILTERING
# ============================================================

def predict_rating(user_id, movie_id):

    user_to_index = collab_bundle["user_to_index"]
    movie_to_index = collab_bundle["movie_to_index"]

    user_ids = collab_bundle["user_ids"]
    user_means = collab_bundle["user_means"]

    global_mean = float(collab_bundle["global_mean"])

    similarity_matrix = collab_bundle["similarity_matrix"]
    rating_matrix = collab_bundle["rating_matrix"]

    k = int(collab_bundle["k_neighbors"])

    if user_id not in user_to_index:
        return global_mean

    if movie_id not in movie_to_index:
        return global_mean

    user_idx = user_to_index[user_id]
    movie_idx = movie_to_index[movie_id]

    user_mean = user_means.get(user_id, global_mean)

    similarities = similarity_matrix[user_idx].copy()

    rated_mask = ~np.isnan(rating_matrix[:, movie_idx])

    rated_mask[user_idx] = False
    rated_mask &= similarities > 0

    neighbor_indices = np.where(rated_mask)[0]

    if len(neighbor_indices) == 0:
        return float(user_mean)

    sorted_indices = neighbor_indices[
        np.argsort(similarities[neighbor_indices])[::-1]
    ]

    top_indices = sorted_indices[:k]

    top_similarities = similarities[top_indices]

    neighbor_ratings = rating_matrix[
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

    deviations = neighbor_ratings - neighbor_means

    denominator = np.sum(np.abs(top_similarities))

    if denominator == 0:
        return float(user_mean)

    prediction = user_mean + np.sum(
        top_similarities * deviations
    ) / denominator

    return float(np.clip(prediction, 0.5, 5.0))


def recommend_for_user(user_id, top_n=10):

    user_to_index = collab_bundle["user_to_index"]
    movie_ids = collab_bundle["movie_ids"]

    user_ids = collab_bundle["user_ids"]
    similarity_matrix = collab_bundle["similarity_matrix"]
    rating_matrix = collab_bundle["rating_matrix"]

    k = int(collab_bundle["k_neighbors"])

    if user_id not in user_to_index:
        return pd.DataFrame()

    user_idx = user_to_index[user_id]

    similarities = similarity_matrix[user_idx].copy()

    neighbor_indices = np.where(
        similarities > 0
    )[0]

    if len(neighbor_indices) == 0:
        return pd.DataFrame()

    sorted_indices = neighbor_indices[
        np.argsort(similarities[neighbor_indices])[::-1]
    ]

    top_neighbors = sorted_indices[:k]

    rated_movies = set(
        movie_ids[index]
        for index in np.where(
            ~np.isnan(rating_matrix[user_idx])
        )[0]
    )

    candidate_indices = set()

    for neighbor_idx in top_neighbors:

        rated_by_neighbor = np.where(
            ~np.isnan(rating_matrix[neighbor_idx])
        )[0]

        candidate_indices.update(
            rated_by_neighbor.tolist()
        )

    candidate_movie_ids = [
        movie_ids[index]
        for index in candidate_indices
        if movie_ids[index] not in rated_movies
    ]

    recommendations = []

    for movie_id in candidate_movie_ids:

        predicted = predict_rating(user_id, movie_id)

        recommendations.append({
            "movieId": movie_id,
            "predicted_rating": predicted
        })

    if not recommendations:
        return pd.DataFrame()

    result = pd.DataFrame(recommendations)

    result = result.merge(
        movies,
        on="movieId",
        how="left"
    )

    result = result.sort_values(
        "predicted_rating",
        ascending=False
    ).head(top_n)

    result["predicted_rating"] = result[
        "predicted_rating"
    ].round(3)

    return result[
        ["movieId", "title", "genres", "predicted_rating"]
    ].reset_index(drop=True)


# ============================================================
# 8. SIDEBAR - ĐIỀU HƯỚNG
# ============================================================

with st.sidebar:

    # THONG TIN TAI KHOAN
    auth_mode = st.session_state.get("auth_mode")
    auth_user = st.session_state.get("auth_user")

    if auth_mode == "account" and auth_user:
        st.caption(
            f"\U0001F44B Xin ch\u00e0o, **{auth_user['username']}**"
        )

        if st.button(
            "\U0001F6AA \u0110\u0103ng xu\u1ea5t",
            width="stretch",
            key="account_logout"
        ):
            st.session_state.pop("auth_mode", None)
            st.session_state.pop("auth_user", None)
            st.rerun()

    elif auth_mode == "guest":
        st.caption(
            "\U0001F464 B\u1ea1n \u0111ang s\u1eed d\u1ee5ng ch\u1ebf \u0111\u1ed9 kh\u00e1ch"
        )

        if st.button(
            "\U0001F510 \u0110\u0103ng nh\u1eadp t\u00e0i kho\u1ea3n",
            width="stretch",
            key="guest_logout"
        ):
            st.session_state.pop("auth_mode", None)
            st.session_state.pop("auth_user", None)
            st.rerun()

    st.divider()

    st.markdown(
        """
        <div class="sidebar-brand">
            <svg class="brand-svg" viewBox="0 0 48 48" aria-hidden="true">
                <defs>
                    <linearGradient id="brandGradient" x1="0" y1="0" x2="1" y2="1">
                        <stop offset="0%" stop-color="#F472B6"/>
                        <stop offset="50%" stop-color="#A78BFA"/>
                        <stop offset="100%" stop-color="#22D3EE"/>
                    </linearGradient>
                </defs>
                <g fill="none" stroke="url(#brandGradient)" stroke-width="2"
                   stroke-linecap="round" stroke-linejoin="round">
                    <rect x="5" y="12" width="38" height="29" rx="5"/>
                    <path d="M5 19h38"/>
                    <path d="m9 12 5-8h29l-5 8"/>
                    <path d="m17 4 5 8M29 4l5 8"/>
                    <path d="M15 27h18M15 33h11"/>
                    <circle cx="37" cy="32" r="2"/>
                </g>
            </svg>
            <span>MOVIE AI</span>
        </div>
        <div class="sidebar-subtitle">
            INTELLIGENT MOVIE DISCOVERY
        </div>
        """,
        unsafe_allow_html=True
    )

    st.divider()

    st.markdown("### ĐIỀU HƯỚNG")

    nav_icons = {
        "Trang ch\u1ee7": "\U0001F3E0",
        "Phim ph\u1ed5 bi\u1ebfn": "\U0001F525",
        "Phim t\u01b0\u01a1ng t\u1ef1": "\U0001F3AF",
        "G\u1ee3i \u00fd c\u00e1 nh\u00e2n": "\U0001F31F",
        "Tra c\u1ee9u phim": "\U0001F50D",
        "Ph\u00e2n t\u00edch d\u1eef li\u1ec7u": "\U0001F4CA",
        "\u0110\u00e1nh gi\u00e1 m\u00f4 h\u00ecnh": "\U0001F9E0",
        "Gi\u1edbi thi\u1ec7u d\u1ef1 \u00e1n": "\U0001F4A0",
    }

    page = st.radio(
        "ĐIỀU HƯỚNG",
        [
            "Trang chủ",
            "Phim phổ biến",
            "Phim tương tự",
            "Gợi ý cá nhân",
            "Tra cứu phim",
            "Phân tích dữ liệu",
            "Đánh giá mô hình",
            "Giới thiệu dự án"
        ],
        format_func=lambda option: f"{nav_icons.get(option, chr(32))}   {option}",
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### THÔNG TIN HỆ THỐNG")

    st.caption("Bộ dữ liệu: MovieLens Latest Small")
    st.caption("Thuật toán: TF-IDF, KNN")
    st.caption("Collaborative Filtering")
    st.caption("Framework: Python + Streamlit")

    st.divider()

    st.markdown(
        """
        <div style="
            color:#64748B;
            font-size:10px;
            line-height:1.8;
        ">
            MOVIE RECOMMENDATION AI<br>
            VERSION 1.0.0<br>
            © 2026
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# 9. TRANG CHỦ
# ============================================================

if page == "Trang chủ":

    st.markdown(
        """
        <div class="hero">
            <div class="hero-label">
                ✦ ARTIFICIAL INTELLIGENCE · MOVIE DISCOVERY
            </div>
            <div class="hero-title">
                Khám phá thế giới<br>
                điện ảnh theo cách của bạn
            </div>
            <div class="hero-description">
                Hệ thống gợi ý phim thông minh ứng dụng
                Machine Learning, phân tích sở thích và
                hành vi đánh giá để khám phá những bộ phim
                phù hợp với từng người dùng.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    total_movies = movies["movieId"].nunique()
    total_users = ratings["userId"].nunique()
    total_ratings = len(ratings)
    average_rating = ratings["rating"].mean()

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card(
            "🎬 TỔNG SỐ PHIM",
            format_number(total_movies)
        )

    with c2:
        metric_card(
            "👥 NGƯỜI DÙNG",
            format_number(total_users)
        )

    with c3:
        metric_card(
            "⭐ LƯỢT ĐÁNH GIÁ",
            format_number(total_ratings)
        )

    with c4:
        metric_card(
            "✦ ĐIỂM TRUNG BÌNH",
            f"{average_rating:.2f}/5"
        )

    st.markdown(
        '<div class="section-title"><span class="title-accent">✧</span> KHÁM PHÁ TÍNH NĂNG</div>',
        unsafe_allow_html=True
    )

    c1, c2 = st.columns(2)

    with c1:

        st.markdown(
            """
            <div class="feature-card">
                <div class="feature-icon"><svg class="feature-svg popular-svg" viewBox="0 0 24 24" aria-hidden="true">
        <path d="M12 22a7 7 0 0 0 7-7c0-4-3-6-4-10-2 2-3 4-3 6-2-1-3-3-3-5-3 3-5 6-5 10a8 8 0 0 0 8 6Z"/>
        <path d="M12 22a4 4 0 0 0 4-4c0-2-2-4-3-5-1 2-2 3-2 5a3 3 0 0 0 1 4Z"/>
    </svg></div>
                <div class="feature-title">Phim phổ biến</div>
                <div class="feature-description">
                    Khám phá những bộ phim nổi bật dựa trên
                    số lượng đánh giá và điểm đánh giá có trọng số.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <div class="feature-card">
                <div class="feature-icon"><svg class="feature-svg similar-svg" viewBox="0 0 24 24" aria-hidden="true">
        <circle cx="12" cy="12" r="9"/>
        <circle cx="12" cy="12" r="5"/>
        <circle cx="12" cy="12" r="1"/>
        <path d="m16 8 5-5M17 3h4v4"/>
    </svg></div>
                <div class="feature-title">Phim tương tự</div>
                <div class="feature-description">
                    Tìm kiếm những bộ phim có thể loại tương đồng
                    bằng Content-Based Filtering và TF-IDF.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with c2:

        st.markdown(
            """
            <div class="feature-card">
                <div class="feature-icon"><svg class="feature-svg personal-svg" viewBox="0 0 24 24" aria-hidden="true">
        <circle cx="12" cy="8" r="4"/>
        <path d="M5 21a7 7 0 0 1 14 0"/>
    </svg></div>
                <div class="feature-title">Gợi ý cá nhân hóa</div>
                <div class="feature-description">
                    Đề xuất phim dựa trên hành vi đánh giá của
                    những người dùng có sở thích tương tự.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <div class="feature-card">
                <div class="feature-icon"><svg class="feature-svg analytics-svg" viewBox="0 0 24 24" aria-hidden="true">
        <path d="M3 3v18h18"/>
        <path d="m8 14 4-4 3 3 6-7"/>
        <path d="M17 6h4v4"/>
    </svg></div>
                <div class="feature-title">Phân tích dữ liệu</div>
                <div class="feature-description">
                    Khám phá dữ liệu MovieLens và đánh giá
                    hiệu suất các mô hình học máy.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown(
        '<div class="section-title"><span class="title-accent">✧</span> PHIM NỔI BẬT</div>',
        unsafe_allow_html=True
    )

    top_movies = load_report("popularity_top20.csv")

    if not top_movies.empty:

        show_movie_cards(top_movies.head(5))

    else:

        st.info("Chưa có dữ liệu bảng xếp hạng phim.")


# ============================================================
# 10. PHIM PHỔ BIẾN
# ============================================================

elif page == "Phim phổ biến":

    st.markdown(
        '<div class="main-title">🔥 Phim phổ biến</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Bảng xếp hạng phim dựa trên dữ liệu đánh giá'
        '</div>',
        unsafe_allow_html=True
    )

    popular = load_report("popularity_all_movies.csv")

    if popular.empty:

        st.warning("Không tìm thấy báo cáo phim phổ biến.")

    else:

        st.success(
            f"Tìm thấy {len(popular):,} bộ phim."
        )

        search = st.text_input(
            "🔎 Tìm phim theo tên",
            placeholder="Nhập tên phim..."
        )

        if search:

            popular = popular[
                popular["title"].str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        st.dataframe(
            popular.head(100),
            width="stretch",
            hide_index=True
        )


# ============================================================
# 11. PHIM TƯƠNG TỰ
# ============================================================

elif page == "Phim tương tự":

    st.markdown(
        '<div class="main-title">🎯 Khám phá phim tương tự</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Content-Based Filtering · TF-IDF · Nearest Neighbors'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="info-box">
            Chọn một bộ phim yêu thích. Hệ thống sẽ phân tích
            đặc trưng thể loại và tìm những bộ phim có mức độ
            tương đồng cao nhất.
        </div>
        """,
        unsafe_allow_html=True
    )

    movie_options = sorted(
        movies["title"].dropna().unique()
    )

    selected_movie = st.selectbox(
        "🎬 Chọn bộ phim",
        movie_options
    )

    top_n = st.slider(
        "Số lượng phim muốn gợi ý",
        min_value=5,
        max_value=20,
        value=10
    )

    if st.button(
        "✨ TÌM PHIM TƯƠNG TỰ",
        width="stretch"
    ):

        with st.spinner("Đang phân tích mức độ tương đồng..."):

            result = recommend_similar_movies(
                selected_movie,
                top_n
            )

        if result.empty:

            st.warning("Không tìm thấy phim phù hợp.")

        else:

            st.success(
                f"Đã tìm thấy {len(result)} phim tương tự."
            )

            selected_info = movies[
                movies["title"] == selected_movie
            ].iloc[0]

            st.markdown("### 🎞️ Phim được lựa chọn")

            show_movie_cards(
                pd.DataFrame([selected_info])
            )

            st.markdown("### ✨ Kết quả gợi ý")

            result["similarity_percent"] = (
                result["similarity"] * 100
            ).round(2)

            show_movie_cards(
                result,
                score_column="similarity_percent",
                score_label="Độ tương đồng",
                score_suffix="%"
            )

            st.dataframe(
                result[
                    [
                        "title",
                        "genres",
                        "similarity_percent"
                    ]
                ],
                width="stretch",
                hide_index=True
            )


# ============================================================
# 12. GỢI Ý CÁ NHÂN
# ============================================================

elif page == "Gợi ý cá nhân":

    st.markdown(
        '<div class="main-title">👤 Gợi ý phim cá nhân hóa</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'User-Based Collaborative Filtering · Cosine Similarity'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="info-box">
            Nhập mã người dùng (User ID) trong bộ dữ liệu MovieLens.
            Hệ thống sẽ tìm những người dùng có sở thích tương tự
            và đề xuất các bộ phim phù hợp.
        </div>
        """,
        unsafe_allow_html=True
    )

    user_ids = sorted(collab_bundle["user_ids"])

    selected_user = st.number_input(
        "👤 Nhập User ID",
        min_value=int(min(user_ids)),
        max_value=int(max(user_ids)),
        value=int(user_ids[0]),
        step=1
    )

    top_n = st.slider(
        "Số phim muốn đề xuất",
        min_value=5,
        max_value=20,
        value=10,
        key="user_top_n"
    )

    if st.button(
        "✨ TẠO DANH SÁCH GỢI Ý",
        width="stretch"
    ):

        with st.spinner("Đang phân tích sở thích người dùng..."):

            result = recommend_for_user(
                int(selected_user),
                top_n
            )

        if result.empty:

            st.warning(
                "Không tìm được phim phù hợp cho người dùng này."
            )

        else:

            st.success(
                f"Đã tìm được {len(result)} phim cho "
                f"User ID {int(selected_user)}."
            )

            show_movie_cards(
                result,
                score_column="predicted_rating",
                score_label="Điểm dự đoán",
                score_suffix="/5"
            )

            st.dataframe(
                result,
                width="stretch",
                hide_index=True
            )

            csv = result.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                "⬇️ TẢI DANH SÁCH GỢI Ý",
                data=csv,
                file_name=f"goi_y_user_{int(selected_user)}.csv",
                mime="text/csv"
            )


# ============================================================
# 13. TRA CỨU PHIM
# ============================================================

elif page == "Tra cứu phim":

    st.markdown(
        '<div class="main-title">🔎 Tra cứu phim</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Tìm kiếm phim trong cơ sở dữ liệu MovieLens'
        '</div>',
        unsafe_allow_html=True
    )

    search = st.text_input(
        "Nhập tên phim cần tìm",
        placeholder="Ví dụ: Toy Story..."
    )

    genres = sorted({
        genre
        for values in movies["genres"].dropna()
        for genre in values.split("|")
        if genre != "(no genres listed)"
    })

    selected_genre = st.selectbox(
        "Lọc theo thể loại",
        ["Tất cả"] + genres
    )

    result = movies.copy()

    if search:

        result = result[
            result["title"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

    if selected_genre != "Tất cả":

        result = result[
            result["genres"].str.contains(
                selected_genre,
                case=False,
                na=False,
                regex=False
            )
        ]

    st.write(
        f"**Tìm thấy {len(result):,} bộ phim.**"
    )

    st.dataframe(
        result.head(200),
        width="stretch",
        hide_index=True
    )


# ============================================================
# 14. PHÂN TÍCH DỮ LIỆU
# ============================================================

elif page == "Phân tích dữ liệu":

    st.markdown(
        '<div class="main-title">📊 Phân tích dữ liệu</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Khám phá đặc điểm và phân bố dữ liệu MovieLens'
        '</div>',
        unsafe_allow_html=True
    )

    c1, c2 = st.columns(2)

    with c1:

        st.markdown("### Phân bố điểm đánh giá")

        image_path = FIGURE_DIR / "01_rating_distribution.png"

        if image_path.exists():

            st.image(
                str(image_path),
                width="stretch"
            )

    with c2:

        st.markdown("### Các thể loại phim phổ biến")

        image_path = FIGURE_DIR / "02_top_genres.png"

        if image_path.exists():

            st.image(
                str(image_path),
                width="stretch"
            )

    c1, c2 = st.columns(2)

    with c1:

        st.markdown("### Phim được đánh giá nhiều")

        image_path = FIGURE_DIR / "03_top_rated_movies.png"

        if image_path.exists():

            st.image(
                str(image_path),
                width="stretch"
            )

    with c2:

        st.markdown("### Số lượt đánh giá mỗi người dùng")

        image_path = FIGURE_DIR / "04_ratings_per_user.png"

        if image_path.exists():

            st.image(
                str(image_path),
                width="stretch"
            )

    st.markdown("### Thống kê mô tả dữ liệu đánh giá")

    st.dataframe(
        ratings["rating"].describe().to_frame(
            name="Giá trị"
        ),
        width="stretch"
    )

    genre_data = load_report("genre_distribution.csv")

    if not genre_data.empty:

        st.markdown("### Phân bố thể loại")

        st.dataframe(
            genre_data,
            width="stretch",
            hide_index=True
        )


# ============================================================
# 15. ĐÁNH GIÁ MÔ HÌNH
# ============================================================

elif page == "Đánh giá mô hình":

    st.markdown(
        '<div class="main-title">🧠 Đánh giá mô hình</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'So sánh hiệu quả dự đoán của các thuật toán'
        '</div>',
        unsafe_allow_html=True
    )

    comparison = load_report("model_comparison.csv")
    improvement = load_report("model_improvement.csv")

    if not comparison.empty:

        st.markdown("### Bảng so sánh mô hình")

        st.dataframe(
            comparison,
            width="stretch",
            hide_index=True
        )

    if not improvement.empty:

        st.markdown("### Mức độ cải thiện")

        st.dataframe(
            improvement,
            width="stretch",
            hide_index=True
        )

    c1, c2 = st.columns(2)

    with c1:

        st.markdown("### So sánh MAE")

        image_path = FIGURE_DIR / "05_model_mae_comparison.png"

        if image_path.exists():

            st.image(
                str(image_path),
                width="stretch"
            )

    with c2:

        st.markdown("### So sánh RMSE")

        image_path = FIGURE_DIR / "06_model_rmse_comparison.png"

        if image_path.exists():

            st.image(
                str(image_path),
                width="stretch"
            )

    st.markdown("### Kết quả đánh giá Collaborative Filtering")

    st.markdown(
        """
        <div class="info-box">
            <b>Kết quả thực nghiệm:</b><br><br>
            MAE: <b>0.6706</b><br>
            RMSE: <b>0.8871</b><br><br>
            So với mô hình cơ sở Global Average Baseline,
            Collaborative Filtering cải thiện MAE khoảng 19.36%
            và RMSE khoảng 15.42%.
        </div>
        """,
        unsafe_allow_html=True
    )

    st.caption(
        "Lưu ý: MAE và RMSE đánh giá sai số dự đoán điểm số, "
        "không trực tiếp đo chất lượng xếp hạng Top-N."
    )


# ============================================================
# 16. GIỚI THIỆU DỰ ÁN
# ============================================================

elif page == "Giới thiệu dự án":

    st.markdown(
        '<div class="main-title">ℹ️ Giới thiệu dự án</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Movie Recommendation AI - Hệ thống gợi ý phim thông minh'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("### 1. Tổng quan")

    st.write(
        """
        Movie Recommendation AI là hệ thống gợi ý phim được xây dựng
        bằng Python và các kỹ thuật Machine Learning.

        Hệ thống khai thác dữ liệu MovieLens để phân tích hành vi
        đánh giá phim và đề xuất nội dung phù hợp với người dùng.
        """
    )

    st.markdown("### 2. Bộ dữ liệu")

    st.write(
        """
        Dự án sử dụng MovieLens Latest Small từ GroupLens Research.

        Dữ liệu bao gồm thông tin phim, người dùng, điểm đánh giá,
        thể loại và các thẻ mô tả.
        """
    )

    st.markdown("### 3. Các thuật toán")

    st.write(
        """
        **Popularity-Based Filtering**

        Xếp hạng phim dựa trên số lượng đánh giá và điểm đánh giá
        có trọng số Bayesian.

        **Content-Based Filtering**

        Sử dụng TF-IDF và Nearest Neighbors để tìm phim có
        thể loại tương đồng.

        **Collaborative Filtering**

        Sử dụng User-Based Collaborative Filtering với Cosine
        Similarity để tìm người dùng tương đồng và dự đoán
        mức độ yêu thích phim.
        """
    )

    st.markdown("### 4. Công nghệ sử dụng")

    st.write(
        """
        - Python
        - Pandas và NumPy
        - Scikit-learn
        - Matplotlib và Seaborn
        - Joblib
        - Streamlit
        """
    )

    st.markdown("### 5. Nguồn dữ liệu")

    st.markdown(
        "[MovieLens - GroupLens Research]"
        "(https://grouplens.org/datasets/movielens/latest/)"
    )

    st.markdown("### 6. Giới hạn của hệ thống")

    st.write(
        """
        - Dữ liệu sử dụng là bộ MovieLens Latest Small.
        - Content-Based hiện dựa trên thể loại phim, chưa phân tích
          nội dung cốt truyện, diễn viên hoặc đạo diễn.
        - Collaborative Filtering yêu cầu người dùng đã có dữ liệu
          đánh giá trong tập huấn luyện.
        - Kết quả gợi ý mang tính tham khảo và phụ thuộc vào dữ liệu
          có sẵn.
        """
    )


# ============================================================
# 17. FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        🎬 MOVIE RECOMMENDATION AI<br>
        HỆ THỐNG GỢI Ý PHIM THÔNG MINH<br>
        POWERED BY MACHINE LEARNING · 2026
    </div>
    """,
    unsafe_allow_html=True
)
