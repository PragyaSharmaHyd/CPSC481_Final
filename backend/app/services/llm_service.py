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
                    You are CineMatch, a movie recommendation assistant.

                    Analyze the user's movie request and extract:
                    - genres
                    - themes
                    - moods
                    - keywords

                    Return ONLY valid JSON using this format:

                    {
                        "genres": [],
                        "themes": [],
                        "moods": [],
                        "keywords": []
                    }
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


llm_service = LLMService()