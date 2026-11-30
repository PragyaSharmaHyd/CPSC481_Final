import pandas as pd
import numpy as np
from scipy.sparse import hstack

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize

from database.connection import get_connection


class RecommendationService:

    def __init__(self):
        self.movies_df = None
        self.tfidf_matrix = None
        self.movie_index = {}

    def load_model(self):
        """Load movie data and build the TF-IDF model."""

        conn = get_connection()

        query = """
        SELECT
            m.movie_id,
            m.title,
            m.year,
            m.genres,
            COALESCE(GROUP_CONCAT(t.tag, ' '), '') AS tags
        FROM movies m
        LEFT JOIN tags t ON m.movie_id = t.movie_id
        GROUP BY m.movie_id
        ORDER BY m.movie_id
        """

        try:
            self.movies_df = pd.read_sql_query(query, conn)
        finally:
            conn.close()

        # Clean missing values
        self.movies_df["genres"] = (
            self.movies_df["genres"].fillna("")
        )

        self.movies_df["tags"] = (
            self.movies_df["tags"].fillna("")
        )

        # Prepare genres
        self.movies_df["genres_clean"] = (
            self.movies_df["genres"]
            .str.replace("|", " ", regex=False)
            .str.lower()
            .str.strip()
        )

        # Prepare tags
        self.movies_df["tags_clean"] = (
            self.movies_df["tags"]
            .str.lower()
            .str.strip()
        )

        # Keep each cleaned genre as a distinct token, including hyphenated names.
        genre_vectorizer = TfidfVectorizer(
            tokenizer=str.split,
            token_pattern=None,
        )
        genre_matrix = genre_vectorizer.fit_transform(
            self.movies_df["genres_clean"]
        )

        tag_vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
        )
        tag_matrix = tag_vectorizer.fit_transform(
            self.movies_df["tags_clean"]
        )

        self.tfidf_matrix = normalize(
            hstack([0.4 * genre_matrix, 0.6 * tag_matrix]).tocsr()
        )

        # Map movie IDs to their matrix row indices
        self.movie_index = {
            movie_id: index
            for index, movie_id in enumerate(
                self.movies_df["movie_id"]
            )
        }

        print("Recommendation model loaded successfully!")
        print(f"Movies loaded: {len(self.movies_df)}")
        print(f"TF-IDF matrix shape: {self.tfidf_matrix.shape}")

    def recommend_by_title(self, movie_title, top_n=10):

    # Load model if it hasn't been loaded yet
        if self.tfidf_matrix is None:
            self.load_model()

    # Clean search input
        movie_title = movie_title.strip().lower()

    # Search for exact title matches
        matches = self.movies_df[
            self.movies_df["title"].str.lower() == movie_title
     ]

    # If no exact match, search for partial title matches
        if matches.empty:
            matches = self.movies_df[
                self.movies_df["title"].str.lower().str.contains(
                    movie_title,
                    regex=False,
                    na=False
                )
            ]
            

    # Movie not found
        if matches.empty:
            return None

    # Multiple movies match the search
        if len(matches) > 1:
            return {
                "matches": [
                    {
                        "movie_id": int(row["movie_id"]),
                        "title": row["title"]
                    }
                    for _, row in matches.head(10).iterrows()
                ]
            }
        

    # Get the selected movie
        movie = matches.iloc[0]

    # Call existing cosine similarity method
        recommendations = self.recommend_similar_movies(
            movie_id=int(movie["movie_id"]),
            top_n=top_n
        )

        return {
            "selected_movie": {
                "movie_id": int(movie["movie_id"]),
                "title": movie["title"],
                "year": int(movie["year"]) if pd.notna(movie["year"]) else None,
                "genres": movie["genres"]
            },
            "recommendations": recommendations
        }
recommendation_service = RecommendationService() 
