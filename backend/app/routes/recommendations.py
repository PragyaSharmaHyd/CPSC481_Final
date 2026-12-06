from fastapi import APIRouter, HTTPException, Query

from app.services.recommendation_service import recommendation_service

router = APIRouter(
    prefix="/recommendations",
    tags=["Recommendations"]
)


@router.get("/")
def get_recommendations_by_title(
    movie_title: str,
    top_n: int = Query(default=10, ge=1, le=50)
):
    result = recommendation_service.recommend_by_title(
        movie_title=movie_title,
        top_n=top_n
    )

    if result is None:
        raise HTTPException(
            status_code=404,
            detail=f"No movie found matching '{movie_title}'"
        )

    # If multiple movies match the title
    if "matches" in result:
        return {
            "message": "Multiple movies found. Please select one.",
            "matches": result["matches"]
        }

    return {
        "movie": result["selected_movie"],
        "count": len(result["recommendations"]),
        "recommendations": result["recommendations"]
    }

@router.get("/search")
def recommend_by_query(
    query: str,
    top_n: int = 10
):
    results = recommendation_service.recommend_by_query(
        query=query,
        top_n=top_n
    )

    if results is None:
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid search query."
        )

    return results