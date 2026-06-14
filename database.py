import os
from sqlmodel import SQLModel, create_engine, Session

# Define path for SQLite database file in the same directory as database.py
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "movies.db")
SQLITE_URL = f"sqlite:///{DATABASE_PATH}"

# For SQLite, we set check_same_thread to False for multithreaded requests in FastAPI
connect_args = {"check_same_thread": False}
engine = create_engine(SQLITE_URL, connect_args=connect_args)

def create_db_and_tables():
    """Initializes the database and creates SQL tables based on defined models."""
    SQLModel.metadata.create_all(engine)

def get_session():
    """FastAPI dependency to provide a database session and clean up after requests."""
    with Session(engine) as session:
        yield session
