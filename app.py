import streamlit as st
import pickle
import pandas as pd
import requests

# -------------------- CONFIG --------------------
API_KEY = "e75596b86fe2033d89c2922815dc03f4"
IMG_BASE_URL = "https://image.tmdb.org/t/p/w500"

# -------------------- FUNCTIONS --------------------

@st.cache_data(show_spinner=False)
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}"
    
    try:
        response = requests.get(
            url,
            timeout=5,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        if response.status_code != 200:
            return None

        data = response.json()
        poster_path = data.get("poster_path")

        if poster_path:
            return IMG_BASE_URL + poster_path
        return None

    except requests.exceptions.RequestException:
        return None


def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_movies = []
    recommended_posters = []

    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movies.append(movies.iloc[i[0]].title)
        recommended_posters.append(fetch_poster(movie_id))

    return recommended_movies, recommended_posters


# -------------------- LOAD DATA --------------------
movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)

similarity = pickle.load(open('similarity.pkl', 'rb'))


# -------------------- PAGE CONFIG --------------------
st.set_page_config(page_title="Netflix Recommender", layout="wide")

# -------------------- CUSTOM CSS --------------------
st.markdown("""
<style>
body {
    background-color: #0e1117;
}
.main-title {
    font-size: 3rem;
    font-weight: bold;
    color: #E50914;
}
.sub-text {
    color: #aaa;
}
.movie-card {
    background-color: #181818;
    padding: 10px;
    border-radius: 12px;
    text-align: center;
    transition: transform 0.3s ease;
}
.movie-card:hover {
    transform: scale(1.08);
}
.movie-title {
    font-size: 15px;
    font-weight: bold;
    color: white;
    margin-top: 10px;
}
</style>
""", unsafe_allow_html=True)

# -------------------- HEADER --------------------
st.markdown('<div class="main-title">🎬 Movie Recommender</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-text">Discover movies like Netflix 🍿</div>', unsafe_allow_html=True)

# -------------------- SEARCH --------------------
selected_movie = st.selectbox(
    "🔍 Search your movie:",
    movies['title'].values
)

# -------------------- BUTTON --------------------
if st.button('🔥 Show Recommendations'):
    names, posters = recommend(selected_movie)

    st.markdown("## Recommended For You")

    cols = st.columns(5)

    for i in range(5):
        with cols[i]:
            st.markdown('<div class="movie-card">', unsafe_allow_html=True)

            if posters[i]:
                st.image(posters[i], use_container_width=True)
            else:
                st.image("https://via.placeholder.com/300x450?text=No+Image")

            st.markdown(
                f'<div class="movie-title">{names[i]}</div>',
                unsafe_allow_html=True
            )

            st.markdown('</div>', unsafe_allow_html=True)