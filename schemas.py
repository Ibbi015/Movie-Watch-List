from typing import Optional, List
from sqlmodel import SQLModel, Field
from pydantic import BaseModel, Field as PydanticField

class Movie(SQLModel, table=True):
    """
    SQLModel representing the 'movie' table in SQLite.
    Inherits from both Pydantic and SQLModel to act as schema & database mapping.
    """
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(index=True)
    director: str
    genre: str
    year: int
    status: str = Field(default="want_to_watch")  # 'want_to_watch' or 'watched'
    rating: Optional[int] = Field(default=None, nullable=True)

class MovieCreate(BaseModel):
    """Schema for validating creation requests."""
    title: str = PydanticField(..., min_length=1, description="Movie title")
    director: str = PydanticField(..., min_length=1, description="Director of the movie")
    genre: str = PydanticField(..., min_length=1, description="Primary genre")
    year: int = PydanticField(..., ge=1888, le=2100, description="Release year")
    status: str = PydanticField(default="want_to_watch", description="Watch status (want_to_watch or watched)")
    rating: Optional[int] = PydanticField(default=None, ge=1, le=10, description="Rating from 1 to 10")

class MovieUpdate(BaseModel):
    """Schema for validating update requests. All fields are optional."""
    title: Optional[str] = PydanticField(default=None, min_length=1)
    director: Optional[str] = PydanticField(default=None, min_length=1)
    genre: Optional[str] = PydanticField(default=None, min_length=1)
    year: Optional[int] = PydanticField(default=None, ge=1888, le=2100)
    status: Optional[str] = PydanticField(default=None)
    rating: Optional[int] = PydanticField(default=None, ge=1, le=10)

class MovieRecommendation(BaseModel):
    """Schema representing an individual recommended movie suggestion."""
    title: str
    director: str
    genre: str
    year: int
    reason: str

class GenreRecommendationRequest(BaseModel):
    """Schema for requesting recommendations based on selected genres."""
    genres: List[str] = PydanticField(..., min_items=1)

class GenreRecommendationResponse(BaseModel):
    """Schema containing recommendations list output from the LLM."""
    recommendations: List[MovieRecommendation]

class WatchlistStats(BaseModel):
    """Schema for dashboard stats."""
    total_movies: int
    watched: int
    want_to_watch: int
    average_rating: Optional[float] = None
