
import streamlit as st
from app.tmdb import search_movie_poster

st.set_page_config(page_title="Kiểm tra TMDB")

st.title("Kiểm tra kết nối TMDB")

movie_name = st.text_input(
    "Nhập tên phim",
    "The Dark Knight (2008)"
)

if st.button("Tìm poster"):
    with st.spinner("Đang tìm poster..."):
        poster = search_movie_poster(movie_name)

    if poster:
        st.success("Kết nối TMDB thành công!")
        st.image(poster, width=250)
    else:
        st.warning(
            "Không tìm thấy poster hoặc chưa cấu hình được API Token."
        )
