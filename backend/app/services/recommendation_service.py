import pandas as pd
import numpy as np
from scipy.sparse import hstack

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize
from sentence_transformers import SentenceTransformer
from app.services.llm_service import llm_service

from database.connection import get_connection


class RecommendationService:

    def __init__(self):
        self.movies_df = None
        self.tfidf_matrix = None
        self.movie_index = {}

        # Semantic recommendation model
        self.semantic_model = None
        self.movie_embeddings = None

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

    def recommend_similar_movies(self, movie_id, top_n=10):

        # Load the model if it has not been loaded
        if self.tfidf_matrix is None:
            self.load_model()

        # Check if the movie exists
        if movie_id not in self.movie_index:
            return None

        # Get the index of the selected movie
        index = self.movie_index[movie_id]

        # Calculate cosine similarity
        similarity_scores = cosine_similarity(
            self.tfidf_matrix[index],
            self.tfidf_matrix
        ).flatten()

        # Sort movies from most similar to least similar
        sorted_indices = np.argsort(similarity_scores)[::-1]

        recommendations = []

        # Get the top recommended movies
        for i in sorted_indices:

            # Skip the original movie
            if i == index:
                continue

            movie = self.movies_df.iloc[i]

            recommendations.append({
                "movie_id": int(movie["movie_id"]),
                "title": movie["title"],
                "year": int(movie["year"]) if pd.notna(movie["year"]) else None,
                "genres": movie["genres"],
                "similarity_score": float(similarity_scores[i])
            })

            # Stop when we have enough recommendations
            if len(recommendations) >= top_n:
                break

        return recommendations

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

    def recommend_for_user(self, user_ratings, top_n=10):
        """
        Generate personalized content-based recommendations.

        user_ratings is a list of dictionaries containing:
        movie_id and rating.
        """

        if self.tfidf_matrix is None:
            self.load_model()

        if not user_ratings:
            return []

        # Build a preference profile from the user's ratings
        user_profile = None
        seen_movies = set()

        for item in user_ratings:
            movie_id = int(item["movie_id"])
            rating = float(item["rating"])

            seen_movies.add(movie_id)

            if movie_id not in self.movie_index:
                continue

            # Ratings above 3 increase preference;
            # ratings below 3 decrease preference.
            user_average = np.mean([
                float(item["rating"]) for item in user_ratings
            ])

            if user_average == 0:
                continue

            movie_row = self.movie_index[movie_id]

            weighted_vector = self.tfidf_matrix[movie_row] * user_average

            if user_profile is None:
                user_profile = weighted_vector.copy()
            else:
                user_profile = user_profile + weighted_vector

        if user_profile is None or user_profile.nnz == 0:
            return []

        # Compare the user's preference profile against all movies
        scores = cosine_similarity(
            user_profile,
            self.tfidf_matrix
        ).flatten()

        # Sort by similarity
        sorted_indices = np.argsort(scores)[::-1]

        recommendations = []

        for index in sorted_indices:

            movie = self.movies_df.iloc[index]
            movie_id = int(movie["movie_id"])

            # Don't recommend movies the user has already rated
            if movie_id in seen_movies:
                continue

            recommendations.append({
                "movie_id": movie_id,
                "title": movie["title"],
                "year": int(movie["year"]) if pd.notna(movie["year"]) else None,
                "genres": movie["genres"],
                "similarity_score": float(scores[index])
            })

            if len(recommendations) >= top_n:
                break

        return recommendations

    
    def load_semantic_model(self):
        """Load Sentence Transformer and generate movie embeddings."""

        # Load movie data if it hasn't been loaded
        if self.movies_df is None:
            self.load_model()

        print("Loading Sentence Transformer model...")

        self.semantic_model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        # Combine movie genres and tags into one text profile
        movie_descriptions = (
            self.movies_df["genres_clean"] + " " +
            self.movies_df["tags_clean"]
        ).tolist()

        # Convert movie descriptions into embeddings
        self.movie_embeddings = self.semantic_model.encode(
            movie_descriptions,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        print("Semantic recommendation model loaded successfully!")

    


    def recommend_by_query(self, query, top_n=10):
        """Recommend movies based on a natural-language query."""

        # Validate query
        if not query or not query.strip():
            return None

        # Load semantic model if it hasn't been loaded
        if self.movie_embeddings is None:
            self.load_semantic_model()

        # Convert user's query into an embedding
        query_embedding = self.semantic_model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        # Calculate cosine similarity between query and all movies
        similarity_scores = cosine_similarity(
            query_embedding,
            self.movie_embeddings
        ).flatten()

        # Sort movies by similarity
        sorted_indices = np.argsort(similarity_scores)[::-1]

        recommendations = []

        for i in sorted_indices[:top_n]:

            movie = self.movies_df.iloc[i]

            recommendations.append({
                "movie_id": int(movie["movie_id"]),
                "title": movie["title"],
                "year": int(movie["year"]) if pd.notna(movie["year"]) else None,
                "genres": movie["genres"],
                "similarity_score": float(similarity_scores[i])
            })

        return {
            "query": query,
            "recommendations": recommendations
        }

    def recommend_with_llm(self, user_query, top_n=5):
        """Generate recommendations using the LLM and semantic search."""

        # Interpret the user's request
        preferences = llm_service.interpret_query(user_query)

        # Convert extracted preferences into a searchable query
        search_query = " ".join(
            preferences.get("genres", []) +
            preferences.get("themes", []) +
            preferences.get("moods", []) +
            preferences.get("keywords", [])
        )

        if not search_query.strip():
            search_query = user_query

        # Find relevant movies
        results = self.recommend_by_query(
            query=search_query,
            top_n=top_n
        )

        movies = results["recommendations"]

        # Generate explanations
        explanations = llm_service.explain_recommendations(
            user_query=user_query,
            movies=movies
        )

        # Match explanations to recommended movies
        explanation_map = {
            item["title"]: item["explanation"]
            for item in explanations
        }

        for movie in movies:
            movie["explanation"] = explanation_map.get(
                movie["title"],
                "Recommended based on semantic similarity to your preferences."
            )

        return {
            "original_query": user_query,
            "interpreted_preferences": preferences,
            "recommendations": movies
        }
recommendation_service = RecommendationService() 
