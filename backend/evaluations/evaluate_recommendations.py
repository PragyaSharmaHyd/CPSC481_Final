import pandas as pd
from sklearn.model_selection import train_test_split

from app.services.recommendation_service import recommendation_service
from database.connection import get_connection


def precision_at_k(recommended_ids, relevant_ids, k):
    recommended_ids = recommended_ids[:k]

    hits = len(set(recommended_ids) & set(relevant_ids))

    return hits / k


def recall_at_k(recommended_ids, relevant_ids, k):
    recommended_ids = recommended_ids[:k]

    hits = len(set(recommended_ids) & set(relevant_ids))

    if len(relevant_ids) == 0:
        return 0

    return hits / len(relevant_ids)


def evaluate_model(k=10):

    conn = get_connection()

    ratings_df = pd.read_sql_query(
        "SELECT user_id, movie_id, rating FROM ratings",
        conn
    )

    conn.close()

    precision_scores = []
    recall_scores = []

    users_evaluated = 0
    total_recommendations = 0
    total_relevant_movies = 0
    total_hits = 0

    all_similarity_scores = []

    # Evaluate each user separately
    for user_id, user_ratings in ratings_df.groupby("user_id"):

        # Skip users with too few ratings
        if len(user_ratings) < 5:
            continue

        # Split ratings into training and testing sets
        train_ratings, test_ratings = train_test_split(
            user_ratings,
            test_size=0.2,
            random_state=42
        )

        # Movies the user liked in the test set
        relevant_movies = set(
            test_ratings[test_ratings["rating"] >= 4.0]["movie_id"]
        )

        # Skip users without relevant test movies
        if not relevant_movies:
            continue

        # Generate personalized recommendations
        recommendations = recommendation_service.recommend_for_user(
            train_ratings.to_dict("records"),
            top_n=k
        )

        all_similarity_scores.extend([
            movie["similarity_score"] for movie in recommendations
        ])

        recommended_ids = [
            movie["movie_id"] for movie in recommendations
        ]

        total_recommendations += len(recommended_ids)
        total_relevant_movies += len(relevant_movies)
        total_hits += len(set(recommended_ids) & relevant_movies)

        # Calculate evaluation metrics
        precision = precision_at_k(
            recommended_ids,
            relevant_movies,
            k
        )

        recall = recall_at_k(
            recommended_ids,
            relevant_movies,
            k
        )

        precision_scores.append(precision)
        recall_scores.append(recall)

        users_evaluated += 1

    # Calculate average results across all users
    avg_precision = sum(precision_scores) / len(precision_scores)
    avg_recall = sum(recall_scores) / len(recall_scores)

    print("\n CineMatch Evaluation")
    print(f"Users evaluated: {users_evaluated}")
    print(f"Precision@{k}: {avg_precision:.4f}")
    print(f"Recall@{k}: {avg_recall:.4f}")


    print(f"Total recommendations: {total_recommendations}")
    print(f"Total relevant test movies: {total_relevant_movies}")
    print(f"Total hits: {total_hits}")

    print(
    "Average similarity score:",
    sum(all_similarity_scores) / len(all_similarity_scores)
    )

    print(
        "Minimum similarity score:",
        min(all_similarity_scores)
    )

    print(
        "Maximum similarity score:",
        max(all_similarity_scores)
    )

if __name__ == "__main__":
    evaluate_model(k=10)