
import re
import requests
import streamlit as st

TMDB_BASE_URL = "https://api.themoviedb.org/3"
TMDB_IMAGE_URL = "https://image.tmdb.org/t/p/w500"


def get_tmdb_token():
    """L?y TMDB token t? environment ho?c Streamlit secrets."""
    import os

    token = os.getenv("TMDB_ACCESS_TOKEN", "").strip()
    if token:
        return token

    try:
        return str(st.secrets["TMDB_ACCESS_TOKEN"]).strip()
    except Exception:
        return None



@st.cache_data(ttl=86400, show_spinner=False)
def search_movie_poster(movie_title):
    """
    Tìm poster phim trên TMDB theo tên phim.
    Kết quả được lưu cache trong 24 giờ.
    """
    token = get_tmdb_token()

    if not token or not movie_title:
        return None

    # Tách năm phát hành nếu tiêu đề có dạng: Toy Story (1995)
    match = re.search(r"\((\d{4})\)\s*$", str(movie_title))
    year = match.group(1) if match else None

    clean_title = re.sub(r"\s*\(\d{4}\)\s*$", "", str(movie_title)).strip()

    headers = {
        "Authorization": f"Bearer {token}",
        "accept": "application/json"
    }

    params = {
        "query": clean_title,
        "language": "vi-VN",
        "include_adult": "false"
    }

    if year:
        params["year"] = year

    try:
        response = requests.get(
            f"{TMDB_BASE_URL}/search/movie",
            headers=headers,
            params=params,
            timeout=10
        )

        response.raise_for_status()
        results = response.json().get("results", [])

        if not results:
            return None

        # Ưu tiên kết quả đầu tiên có poster
        for movie in results:
            poster_path = movie.get("poster_path")
            if poster_path:
                return f"{TMDB_IMAGE_URL}{poster_path}"

        return None

    except requests.RequestException:
        return None


def show_movie_poster(movie_title, width=180):
    """Hiển thị poster phim hoặc thông báo nếu không tìm thấy."""
    poster_url = search_movie_poster(movie_title)

    if poster_url:
        st.image(poster_url, width=width)
    else:
        st.markdown(
            """
            <div style="
                height:250px;
                display:flex;
                align-items:center;
                justify-content:center;
                background:#17263c;
                border-radius:12px;
                color:#aab7c8;
                text-align:center;
                padding:12px;
            ">
                Chưa có poster
            </div>
            """,
            unsafe_allow_html=True
        )
