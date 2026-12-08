import os
import json

from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("NRP_API_KEY"),
    base_url=os.getenv("NRP_BASE_URL")
)

MODEL = os.getenv("NRP_MODEL", "qwen3")


class LLMService:

    def interpret_query(self, user_query):
        """Extract movie preferences from a natural-language query."""

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": """
                    You are CineMatch, an interactive movie recommendation assistant. You will receive a user's movie request in natural language. Your task is to analyze the request and extract the following information:
                    - genres: List of movie genres mentioned in the request.
                    - themes: List of themes or topics mentioned in the request.
                    - moods: List of moods or atmospheres mentioned in the request.
                    - keywords: List of any other relevant keywords or descriptors mentioned in the request.
                    - End off your response with a follow-up question regarding what preferences the user has for the movie recommendations.
                    Return ONLY valid JSON using this format:

                    {
                        "genres": [],
                        "themes": [],
                        "moods": [],
                        "keywords": []
                    }

                    Ask clarifying questions if the request is ambiguous or lacks sufficient information. Do not invent any information that is not present in the user's request.
                    Ask for follow-up information if necessary, but do not make assumptions. If the request is clear and complete, return the extracted information in the specified JSON format
                    """
                },
                {
                    "role": "user",
                    "content": user_query
                }
            ],
            temperature=0.3
        )

        result = response.choices[0].message.content

        return json.loads(result)

    def explain_recommendations(self, user_query, movies):
        """Generate explanations for recommended movies."""

        movie_information = [
            {
                "title": movie["title"],
                "genres": movie["genres"]
            }
            for movie in movies
    ]

        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": """
                    You are CineMatch, an interactive movie recommendation assistant.

                    Explain why each movie matches the user's request.

                    Only use the movie titles and genres provided.
                    Do not invent plot details or facts.

                    Return a JSON array containing:
                    - title
                    - explanation
                    """
                },
                {
                    "role": "user",
                    "content": f"""
                    User request: {user_query}

                    Recommended movies:
                    {json.dumps(movie_information)}

                    Explain why each movie matches the request.
                    Return only valid JSON.
                    """
                }
            ],
            temperature=0.5
        )

        return json.loads(response.choices[0].message.content)


llm_service = LLMService()