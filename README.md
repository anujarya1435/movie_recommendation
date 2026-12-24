# 🎬 Movie Recommender

A content-based movie recommendation web app. Search for a movie, view its details and discover similar titles.

**Live demo:** https://movierecommendation-cpwdwp7zy6dnpbmwv5qsay.streamlit.app

## Features

- Trending, popular, top rated, now playing and upcoming movies
- Keyword search with suggestions
- Movie details with poster, backdrop, genres and overview
- Similar movies using TF-IDF and cosine similarity
- Genre-based recommendations
- Responsive dark UI with animations

## Tech stack

- **Frontend:** Streamlit
- **Backend:** FastAPI
- **Recommendation engine:** Scikit-learn, Pandas, NumPy, SciPy
- **Movie data:** TMDB API

## Project structure

```
├── .streamlit/config.toml   # Theme
├── app.py                   # Streamlit frontend
├── main.py                  # FastAPI backend
├── df.pkl                   # Movie data
├── indices.pkl              # Title-to-index map
├── tfidf.pkl                # TF-IDF vectorizer
├── tfidf_matrix.pkl         # TF-IDF matrix
└── requirements.txt
```

## Run locally

1. Clone the repository

   ```bash
   git clone https://github.com/anujarya1435/movie_recommendation.git
   cd movie_recommendation
   ```

2. Create a virtual environment and install dependencies

   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Create a `.env` file with your TMDB API key

   ```
   TMDB_API_KEY=your_key_here
   ```

4. Start the app

   ```bash
   streamlit run app.py
   ```

The app uses the hosted backend by default. To use a local backend, run `uvicorn main:app --reload` in one terminal. Then, in a second terminal, set the address and start the app:

```powershell
$env:API_BASE="http://127.0.0.1:8000"   # macOS/Linux: export API_BASE=http://127.0.0.1:8000
streamlit run app.py
```

## Author

[anujarya1435](https://github.com/anujarya1435)
