import os
import json
import random
from contextlib import asynccontextmanager  # FIX 1: needed for lifespan
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select, func
from dotenv import load_dotenv
from groq import Groq

# Import database connection and schemas
from backend.database import get_session, create_db_and_tables
from backend.schemas import (
    Movie,
    MovieCreate,
    MovieUpdate,
    MovieRecommendation,
    GenreRecommendationRequest,
    GenreRecommendationResponse,
    WatchlistStats
)

# Load environment variables
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
dotenv_path = os.path.join(BASE_DIR, ".env")
load_dotenv(dotenv_path)

# FIX 1: @app.on_event("startup") is deprecated since FastAPI 0.93.
# Use the lifespan context manager instead.
@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(
    title="🎬 Movie Watchlist API",
    description="Backend API for managing a movie watchlist with SQLite and SQLModel, plus Groq LLM movie recommendations.",
    version="1.0.0",
    lifespan=lifespan  # FIX 1 (cont.): pass lifespan here
)

# Enable CORS for direct frontend interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==========================================
# CRUD ENDPOINTS
# ==========================================

@app.post("/movies", response_model=Movie, status_code=status.HTTP_201_CREATED)
def add_movie(movie: MovieCreate, session: Session = Depends(get_session)):
    """Add a new movie to the watchlist."""
    db_movie = Movie.model_validate(movie)
    session.add(db_movie)
    session.commit()
    session.refresh(db_movie)
    return db_movie

@app.get("/movies", response_model=List[Movie])
def get_all_movies(session: Session = Depends(get_session)):
    """Retrieve all movies on the watchlist."""
    movies = session.exec(select(Movie)).all()
    return movies

# FIX 2 & 3: /movies/search and /movies/stats MUST be defined BEFORE /movies/{movie_id}.
# FastAPI matches routes in registration order. Since movie_id is typed as int, a GET
# request to /movies/search or /movies/stats would be captured by /movies/{movie_id}
# first, fail int validation, and return 422 — never reaching the intended handlers.

@app.get("/movies/search", response_model=List[Movie])
def search_movies(query: str, session: Session = Depends(get_session)):
    """Search movies matching title, director, or genre (case-insensitive)."""
    search_pattern = f"%{query}%"
    statement = select(Movie).where(
        (Movie.title.like(search_pattern)) |
        (Movie.director.like(search_pattern)) |
        (Movie.genre.like(search_pattern))
    )
    movies = session.exec(statement).all()
    return movies

@app.get("/movies/stats", response_model=WatchlistStats)
def get_statistics(session: Session = Depends(get_session)):
    """Retrieve database stats (total count, watched count, want-to-watch count, average rating)."""
    total = session.exec(select(func.count(Movie.id))).first() or 0
    watched = session.exec(select(func.count(Movie.id)).where(Movie.status == "watched")).first() or 0
    want_to_watch = session.exec(select(func.count(Movie.id)).where(Movie.status == "want_to_watch")).first() or 0

    # FIX 4: Use .is_not(None) instead of != None for SQLAlchemy NULL checks.
    # Python's != None on a Column object can produce incorrect SQL or linter
    # warnings; .is_not(None) explicitly generates the correct IS NOT NULL clause.
    ratings = session.exec(
        select(Movie.rating)
        .where(Movie.status == "watched")
        .where(Movie.rating.is_not(None))
    ).all()

    avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else None

    return WatchlistStats(
        total_movies=total,
        watched=watched,
        want_to_watch=want_to_watch,
        average_rating=avg_rating
    )

@app.get("/movies/{movie_id}", response_model=Movie)
def get_movie_by_id(movie_id: int, session: Session = Depends(get_session)):
    """Retrieve a single movie by its unique database ID."""
    movie = session.get(Movie, movie_id)
    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Movie with ID {movie_id} not found."
        )
    return movie

@app.put("/movies/{movie_id}", response_model=Movie)
def update_movie(movie_id: int, movie_update: MovieUpdate, session: Session = Depends(get_session)):
    """Update details of an existing movie."""
    db_movie = session.get(Movie, movie_id)
    if not db_movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Movie with ID {movie_id} not found."
        )

    # Exclude unset fields from request body to do partial updates
    update_data = movie_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_movie, key, value)

    session.add(db_movie)
    session.commit()
    session.refresh(db_movie)
    return db_movie

@app.delete("/movies/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_movie(movie_id: int, session: Session = Depends(get_session)):
    """Remove a movie from the watchlist."""
    movie = session.get(Movie, movie_id)
    if not movie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Movie with ID {movie_id} not found."
        )
    session.delete(movie)
    session.commit()
    return

# ==========================================
# EXTRA ENDPOINTS
# ==========================================

@app.get("/movies/status/{status_val}", response_model=List[Movie])
def filter_movies_by_status(status_val: str, session: Session = Depends(get_session)):
    """Filter movies by status: 'want_to_watch' or 'watched'."""
    if status_val not in ["want_to_watch", "watched"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status. Choose either 'want_to_watch' or 'watched'."
        )
    movies = session.exec(select(Movie).where(Movie.status == status_val)).all()
    return movies

# ==========================================
# AI INTEGRATION (GROQ)
# ==========================================

def get_mock_recommendations(genres: List[str], reason_suffix: str = "(offline fallback)") -> GenreRecommendationResponse:
    """Provides high-quality static recommendations as a fallback/offline demo experience."""
    genre_pool = {
        "action": [
            {"title": "Mad Max: Fury Road", "director": "George Miller", "genre": "Action", "year": 2015, "reason": "A visual masterpiece with relentless pacing and amazing practical stunts."},
            {"title": "The Dark Knight", "director": "Christopher Nolan", "genre": "Action", "year": 2008, "reason": "A gripping comic-book thriller with a legendary villain performance."},
            {"title": "John Wick", "director": "Chad Stahelski", "genre": "Action", "year": 2014, "reason": "Sleek choreographies and a masterclass in stylish world-building action."}
        ],
        "sci-fi": [
            {"title": "Inception", "director": "Christopher Nolan", "genre": "Sci-Fi", "year": 2010, "reason": "A brilliant heist movie built around the complex mechanics of dreaming."},
            {"title": "Interstellar", "director": "Christopher Nolan", "genre": "Sci-Fi", "year": 2014, "reason": "A grand, emotional journey through time dilation and interstellar space."},
            {"title": "The Matrix", "director": "Lana & Lilly Wachowski", "genre": "Sci-Fi", "year": 1999, "reason": "A revolutionary cyberpunk thriller that redefined visual effects."}
        ],
        "comedy": [
            {"title": "Superbad", "director": "Greg Mottola", "genre": "Comedy", "year": 2007, "reason": "One of the funniest high school comedies about separation anxiety and friendship."},
            {"title": "The Grand Budapest Hotel", "director": "Wes Anderson", "genre": "Comedy", "year": 2014, "reason": "A whimsical hotel mystery full of brilliant pastel aesthetics and dry wit."},
            {"title": "Booksmart", "director": "Olivia Wilde", "genre": "Comedy", "year": 2019, "reason": "A smart, fast-paced comedy tracking two high-achieving friends on graduation night."}
        ],
        "drama": [
            {"title": "The Shawshank Redemption", "director": "Frank Darabont", "genre": "Drama", "year": 1994, "reason": "A deeply moving film about friendship and persistent hope inside prison walls."},
            {"title": "Whiplash", "director": "Damien Chazelle", "genre": "Drama", "year": 2014, "reason": "An electrifying look at the cost of greatness and obsession under an abusive mentor."},
            {"title": "Parasite", "director": "Bong Joon Ho", "genre": "Drama", "year": 2019, "reason": "A stunning genre-blending masterpiece on class dynamics that won Best Picture."}
        ],
        "horror": [
            {"title": "Get Out", "director": "Jordan Peele", "genre": "Horror", "year": 2017, "reason": "A genius social thriller that keeps you guessing while delivering genuine scares."},
            {"title": "The Shining", "director": "Stanley Kubrick", "genre": "Horror", "year": 1980, "reason": "An atmospheric masterpiece of psychological descent into cabin fever madness."},
            {"title": "Hereditary", "director": "Ari Aster", "genre": "Horror", "year": 2018, "reason": "A deeply unsettling and visually striking exploration of grief and family secrets."}
        ],
        "romance": [
            {"title": "Before Sunrise", "director": "Richard Linklater", "genre": "Romance", "year": 1995, "reason": "A dialogue-driven magic story tracking two travelers spending one night in Vienna."},
            {"title": "La La Land", "director": "Damien Chazelle", "genre": "Romance", "year": 2016, "reason": "A colorful tribute to dreams, Hollywood, and finding love in modern times."},
            {"title": "About Time", "director": "Richard Curtis", "genre": "Romance", "year": 2013, "reason": "A touching film using time-travel to remind us to cherish everyday moments."}
        ]
    }

    selected_recommendations = []

    # Check each genre requested
    for g in genres:
        g_lower = g.lower().strip()
        matched = False
        for category, list_of_movies in genre_pool.items():
            if category in g_lower or g_lower in category:
                selected_recommendations.extend(list_of_movies)
                matched = True

        # If no direct match, add random items to offer variety
        if not matched:
            all_movies = []
            for item in genre_pool.values():
                all_movies.extend(item)
            selected_recommendations.append(random.choice(all_movies))

    # Fallback to general list if no genres provided or matched
    if not selected_recommendations:
        for item in genre_pool.values():
            selected_recommendations.extend(item)

    # Remove duplicate titles
    seen = set()
    unique_recs = []
    for item in selected_recommendations:
        if item["title"] not in seen:
            seen.add(item["title"])
            unique_recs.append(item)

    # Sample exactly 3 random movies from match pool
    random.shuffle(unique_recs)
    sampled = unique_recs[:3]

    formatted_recs = [
        MovieRecommendation(
            title=movie["title"],
            director=movie["director"],
            genre=movie["genre"],
            year=movie["year"],
            reason=f"{movie['reason']} {reason_suffix}"
        )
        for movie in sampled
    ]

    return GenreRecommendationResponse(recommendations=formatted_recs)

@app.post("/movies/suggest", response_model=GenreRecommendationResponse)
def suggest_movies(payload: GenreRecommendationRequest):
    """
    Get AI-generated movie suggestions based on a list of genres.
    Integrates with Groq Llama-3.3-70b LLM. Falls back gracefully to offline suggestions if needed.
    """
    genres = payload.genres
    api_key = os.getenv("GROQ_API_KEY")

    # If the default env key hasn't been set, run the offline fallback
    if not api_key or api_key == "your_api_key_here":
        return get_mock_recommendations(genres, reason_suffix="(no API key configured)")

    try:
        # Initialize Groq Client
        client = Groq(api_key=api_key)

        genres_str = ", ".join(genres)
        prompt = (
            f"Recommend exactly 3 movie recommendations for the following genres: {genres_str}.\n"
            f"Format the output strictly as a JSON object that has a single root key 'recommendations'. "
            f"Under 'recommendations', output a list of objects containing: "
            f"'title' (string), 'director' (string), 'genre' (string, matching one of the requested genres), "
            f"'year' (integer, release year of the movie), and 'reason' (a 1-sentence reason why it fits the request).\n"
            f"Ensure your output is valid JSON and only returns the JSON payload, no markdown blocks or surrounding text."
        )

        # Request a highly available model from Groq
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system",
                    "content": "You are a movie recommendation assistant. You return recommendations strictly as JSON."
                },
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model="llama3-8b-8192",  # Defaulting to fast & JSON-friendly Llama3 model
            response_format={"type": "json_object"},
            temperature=0.7,
        )

        raw_response = chat_completion.choices[0].message.content
        data = json.loads(raw_response)

        recs = []
        for item in data.get("recommendations", []):
            try:
                year_val = int(item.get("year", 2024))
            except (ValueError, TypeError):  # FIX 5: replaced bare except with specific exceptions
                year_val = 2024
            recs.append(MovieRecommendation(
                title=item.get("title", "Unknown Movie"),
                director=item.get("director", "Unknown Director"),
                genre=item.get("genre", genres[0] if genres else "Unknown"),
                year=year_val,
                reason=item.get("reason", "Highly recommended matching genre.")
            ))

        return GenreRecommendationResponse(recommendations=recs[:3])

    except Exception as e:
        # Standard fallback to ensure high reliability
        print(f"Exception during LLM suggestion request: {e}. Falling back to default list.")
        return get_mock_recommendations(genres, reason_suffix="(LLM error, showing curated picks)")