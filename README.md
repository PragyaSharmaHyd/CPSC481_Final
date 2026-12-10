
# CineMatch 🍿
An AI-Powered Movie Recommendation System

## Overview
CineMatch is a movie recommendation application that helps users
discover movies based on their interests. The system uses
content-based filtering, TF-IDF, and cosine similarity to
recommend similar movies through a chatbot interface.

This project was developed for CPSC 481 - Artificial Intelligence
at California State University, Fullerton.

## Features
- Interactive chatbot interface
- Content-based movie recommendations
- Movie search by title
- Recommendations based on movie genres and tags
- Database containing 9,742 movies
- New Chat functionality

## Technologies Used
- Frontend: React, JavaScript, CSS, Vite
- Backend: Python, FastAPI
- Database: SQLite
- Libraries: pandas, NumPy, scikit-learn, SciPy
- Algorithms: TF-IDF and Cosine Similarity

## Dataset
MovieLens Dataset
https://grouplens.org/datasets/movielens/

## How It Works
1. The user enters a movie title.
2. React sends the request to the FastAPI backend.
3. TF-IDF converts movie genres and tags into numerical vectors.
4. Cosine similarity identifies and ranks similar movies.
5. The top recommendations are displayed in the chatbot.

## Installation and Setup

### Backend
Python 3.12 is recommended.

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn pandas numpy scipy scikit-learn sqlalchemy
python -m uvicorn app.main:app --reload
```

Backend: http://localhost:8000

### Frontend
Open a separate terminal from the project root.

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

## Future Improvements
- Improve natural-language query processing
- Integrate LLM-based recommendation explanations
- Provide more personalized movie recommendations

## Contributors
- Dhara Panchal
- [Team Member]
- [Team Member]
