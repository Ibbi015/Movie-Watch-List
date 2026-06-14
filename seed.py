"""
seed.py - Movie Watchlist Database Seeder
Run this script once to populate your database with 50 movies.

Place this file inside your backend/ folder, then run:
    cd backend
    python seed.py
"""

import sys
import os

# Add the backend/ folder itself to path so sibling modules are importable
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlmodel import Session, select
from database import engine, create_db_and_tables
from schemas import Movie

# ──────────────────────────────────────────────
# 50 Movies — diverse genres, directors & years
# ──────────────────────────────────────────────
MOVIES = [
    # ── ACTION ──
    {
        "title": "Mad Max: Fury Road",
        "director": "George Miller",
        "genre": "Action",
        "year": 2015,
        "status": "watched",
        "rating": 9.0,
        "notes": "Non-stop practical-effects masterpiece set in a post-apocalyptic desert.",
    },
    {
        "title": "The Dark Knight",
        "director": "Christopher Nolan",
        "genre": "Action",
        "year": 2008,
        "status": "watched",
        "rating": 9.5,
        "notes": "Heath Ledger's Joker is one of cinema's greatest performances.",
    },
    {
        "title": "John Wick",
        "director": "Chad Stahelski",
        "genre": "Action",
        "year": 2014,
        "status": "watched",
        "rating": 8.5,
        "notes": "Sleek gun-fu choreography with surprisingly emotional stakes.",
    },
    {
        "title": "Top Gun: Maverick",
        "director": "Joseph Kosinski",
        "genre": "Action",
        "year": 2022,
        "status": "watched",
        "rating": 8.5,
        "notes": "A rare sequel that surpasses the original in almost every way.",
    },
    {
        "title": "Mission: Impossible – Fallout",
        "director": "Christopher McQuarrie",
        "genre": "Action",
        "year": 2018,
        "status": "watched",
        "rating": 8.0,
        "notes": "The HALO jump and bathroom fight sequences are jaw-dropping.",
    },
    {
        "title": "Gladiator",
        "director": "Ridley Scott",
        "genre": "Action",
        "year": 2000,
        "status": "want_to_watch",
        "rating": None,
        "notes": "Russell Crowe at his peak in an epic Roman epic.",
    },
    {
        "title": "Die Hard",
        "director": "John McTiernan",
        "genre": "Action",
        "year": 1988,
        "status": "watched",
        "rating": 8.5,
        "notes": "The blueprint for every action movie that followed it.",
    },

    # ── DRAMA ──
    {
        "title": "The Shawshank Redemption",
        "director": "Frank Darabont",
        "genre": "Drama",
        "year": 1994,
        "status": "watched",
        "rating": 9.5,
        "notes": "A timeless story of hope and friendship inside prison walls.",
    },
    {
        "title": "Whiplash",
        "director": "Damien Chazelle",
        "genre": "Drama",
        "year": 2014,
        "status": "watched",
        "rating": 9.0,
        "notes": "J.K. Simmons is terrifyingly brilliant. The finale is unforgettable.",
    },
    {
        "title": "Parasite",
        "director": "Bong Joon-ho",
        "genre": "Drama",
        "year": 2019,
        "status": "watched",
        "rating": 9.5,
        "notes": "A genre-defying masterpiece on class inequality. Best Picture winner.",
    },
    {
        "title": "Schindler's List",
        "director": "Steven Spielberg",
        "genre": "Drama",
        "year": 1993,
        "status": "watched",
        "rating": 9.5,
        "notes": "One of the most important films ever made. Devastating and essential.",
    },
    {
        "title": "12 Angry Men",
        "director": "Sidney Lumet",
        "genre": "Drama",
        "year": 1957,
        "status": "want_to_watch",
        "rating": None,
        "notes": "Single-room legal drama that still feels urgent 60+ years later.",
    },
    {
        "title": "Forrest Gump",
        "director": "Robert Zemeckis",
        "genre": "Drama",
        "year": 1994,
        "status": "watched",
        "rating": 8.5,
        "notes": "An emotional journey through American history via one man's life.",
    },
    {
        "title": "Manchester by the Sea",
        "director": "Kenneth Lonergan",
        "genre": "Drama",
        "year": 2016,
        "status": "want_to_watch",
        "rating": None,
        "notes": "Reportedly one of the most emotionally raw performances Casey Affleck has given.",
    },
    {
        "title": "The Godfather",
        "director": "Francis Ford Coppola",
        "genre": "Drama",
        "year": 1972,
        "status": "watched",
        "rating": 10.0,
        "notes": "The greatest crime drama ever made. Period.",
    },

    # ── SCI-FI ──
    {
        "title": "Inception",
        "director": "Christopher Nolan",
        "genre": "Sci-Fi",
        "year": 2010,
        "status": "watched",
        "rating": 9.0,
        "notes": "A layered heist film that rewards multiple viewings.",
    },
    {
        "title": "Interstellar",
        "director": "Christopher Nolan",
        "genre": "Sci-Fi",
        "year": 2014,
        "status": "watched",
        "rating": 9.0,
        "notes": "Hans Zimmer's score alone is worth the watch.",
    },
    {
        "title": "The Matrix",
        "director": "Lana & Lilly Wachowski",
        "genre": "Sci-Fi",
        "year": 1999,
        "status": "watched",
        "rating": 9.0,
        "notes": "Revolutionized action filmmaking. The red pill scene is iconic.",
    },
    {
        "title": "Arrival",
        "director": "Denis Villeneuve",
        "genre": "Sci-Fi",
        "year": 2016,
        "status": "watched",
        "rating": 8.5,
        "notes": "A cerebral and deeply emotional first-contact story.",
    },
    {
        "title": "Dune",
        "director": "Denis Villeneuve",
        "genre": "Sci-Fi",
        "year": 2021,
        "status": "watched",
        "rating": 8.5,
        "notes": "Visually stunning world-building on an epic scale.",
    },
    {
        "title": "Blade Runner 2049",
        "director": "Denis Villeneuve",
        "genre": "Sci-Fi",
        "year": 2017,
        "status": "want_to_watch",
        "rating": None,
        "notes": "A visually breathtaking sequel that expands the original's world.",
    },
    {
        "title": "2001: A Space Odyssey",
        "director": "Stanley Kubrick",
        "genre": "Sci-Fi",
        "year": 1968,
        "status": "want_to_watch",
        "rating": None,
        "notes": "The definitive cinematic exploration of human evolution and AI.",
    },
    {
        "title": "Ex Machina",
        "director": "Alex Garland",
        "genre": "Sci-Fi",
        "year": 2014,
        "status": "watched",
        "rating": 8.5,
        "notes": "A tense and thought-provoking thriller about AI consciousness.",
    },

    # ── HORROR ──
    {
        "title": "Get Out",
        "director": "Jordan Peele",
        "genre": "Horror",
        "year": 2017,
        "status": "watched",
        "rating": 8.5,
        "notes": "A genius social horror film disguised as a thriller.",
    },
    {
        "title": "Hereditary",
        "director": "Ari Aster",
        "genre": "Horror",
        "year": 2018,
        "status": "watched",
        "rating": 8.0,
        "notes": "The most unsettling family drama in horror cinema.",
    },
    {
        "title": "The Shining",
        "director": "Stanley Kubrick",
        "genre": "Horror",
        "year": 1980,
        "status": "watched",
        "rating": 9.0,
        "notes": "Kubrick and Nicholson at their most menacing.",
    },
    {
        "title": "A Quiet Place",
        "director": "John Krasinski",
        "genre": "Horror",
        "year": 2018,
        "status": "watched",
        "rating": 8.0,
        "notes": "Brilliant sound design creates unbearable tension throughout.",
    },
    {
        "title": "Midsommar",
        "director": "Ari Aster",
        "genre": "Horror",
        "year": 2019,
        "status": "want_to_watch",
        "rating": None,
        "notes": "Daylight horror set at a Scandinavian midsummer festival.",
    },
    {
        "title": "It Follows",
        "director": "David Robert Mitchell",
        "genre": "Horror",
        "year": 2014,
        "status": "want_to_watch",
        "rating": None,
        "notes": "A slow-burn horror with a genuinely original premise.",
    },

    # ── COMEDY ──
    {
        "title": "The Grand Budapest Hotel",
        "director": "Wes Anderson",
        "genre": "Comedy",
        "year": 2014,
        "status": "watched",
        "rating": 8.5,
        "notes": "Visually stunning pastel world with dry wit and a great cast.",
    },
    {
        "title": "Superbad",
        "director": "Greg Mottola",
        "genre": "Comedy",
        "year": 2007,
        "status": "watched",
        "rating": 8.0,
        "notes": "One of the funniest coming-of-age comedies ever made.",
    },
    {
        "title": "Knives Out",
        "director": "Rian Johnson",
        "genre": "Comedy",
        "year": 2019,
        "status": "watched",
        "rating": 8.5,
        "notes": "A witty, modern twist on the classic whodunit — Daniel Craig shines.",
    },
    {
        "title": "The Nice Guys",
        "director": "Shane Black",
        "genre": "Comedy",
        "year": 2016,
        "status": "want_to_watch",
        "rating": None,
        "notes": "Ryan Gosling and Russell Crowe have incredible chemistry.",
    },
    {
        "title": "Booksmart",
        "director": "Olivia Wilde",
        "genre": "Comedy",
        "year": 2019,
        "status": "want_to_watch",
        "rating": None,
        "notes": "Smart, fast-paced, and genuinely funny graduation-night comedy.",
    },

    # ── THRILLER ──
    {
        "title": "Gone Girl",
        "director": "David Fincher",
        "genre": "Thriller",
        "year": 2014,
        "status": "watched",
        "rating": 8.5,
        "notes": "Rosamund Pike delivers one of the decade's best performances.",
    },
    {
        "title": "Se7en",
        "director": "David Fincher",
        "genre": "Thriller",
        "year": 1995,
        "status": "watched",
        "rating": 8.5,
        "notes": "Dark, relentless, and disturbing. The ending is unforgettable.",
    },
    {
        "title": "Zodiac",
        "director": "David Fincher",
        "genre": "Thriller",
        "year": 2007,
        "status": "watched",
        "rating": 8.0,
        "notes": "A masterclass in procedural suspense based on real events.",
    },
    {
        "title": "Prisoners",
        "director": "Denis Villeneuve",
        "genre": "Thriller",
        "year": 2013,
        "status": "watched",
        "rating": 8.5,
        "notes": "Hugh Jackman and Jake Gyllenhaal in a gripping moral maze.",
    },
    {
        "title": "Oldboy",
        "director": "Park Chan-wook",
        "genre": "Thriller",
        "year": 2003,
        "status": "want_to_watch",
        "rating": None,
        "notes": "A landmark of Korean cinema. Intense, stylish, and shocking.",
    },
    {
        "title": "No Country for Old Men",
        "director": "Joel & Ethan Coen",
        "genre": "Thriller",
        "year": 2007,
        "status": "watched",
        "rating": 9.0,
        "notes": "Javier Bardem as Anton Chigurh is one of cinema's scariest villains.",
    },
    {
        "title": "The Silence of the Lambs",
        "director": "Jonathan Demme",
        "genre": "Thriller",
        "year": 1991,
        "status": "watched",
        "rating": 9.0,
        "notes": "Anthony Hopkins has fewer than 20 minutes of screen time yet dominates the film.",
    },

    # ── ROMANCE ──
    {
        "title": "Before Sunrise",
        "director": "Richard Linklater",
        "genre": "Romance",
        "year": 1995,
        "status": "watched",
        "rating": 8.5,
        "notes": "Two strangers, one night in Vienna. Dialogue-driven magic.",
    },
    {
        "title": "La La Land",
        "director": "Damien Chazelle",
        "genre": "Romance",
        "year": 2016,
        "status": "watched",
        "rating": 8.5,
        "notes": "A gorgeous love letter to dreams and the price they demand.",
    },
    {
        "title": "Eternal Sunshine of the Spotless Mind",
        "director": "Michel Gondry",
        "genre": "Romance",
        "year": 2004,
        "status": "watched",
        "rating": 8.5,
        "notes": "A heartbreaking and inventive take on memory and love.",
    },
    {
        "title": "About Time",
        "director": "Richard Curtis",
        "genre": "Romance",
        "year": 2013,
        "status": "want_to_watch",
        "rating": None,
        "notes": "Time travel used to explore what truly matters in life.",
    },

    # ── ANIMATION ──
    {
        "title": "Spirited Away",
        "director": "Hayao Miyazaki",
        "genre": "Animation",
        "year": 2001,
        "status": "watched",
        "rating": 9.5,
        "notes": "Studio Ghibli's finest. A deeply imaginative and emotional journey.",
    },
    {
        "title": "Spider-Man: Into the Spider-Verse",
        "director": "Bob Persichetti, Peter Ramsey, Rodney Rothman",
        "genre": "Animation",
        "year": 2018,
        "status": "watched",
        "rating": 9.0,
        "notes": "Revolutionized animated filmmaking. Every frame is a painting.",
    },
    {
        "title": "WALL-E",
        "director": "Andrew Stanton",
        "genre": "Animation",
        "year": 2008,
        "status": "watched",
        "rating": 8.5,
        "notes": "Pixar's most ambitious film — part sci-fi, part love story, part eco-warning.",
    },

    # ── DOCUMENTARY ──
    {
        "title": "Free Solo",
        "director": "Elizabeth Chai Vasarhelyi, Jimmy Chin",
        "genre": "Documentary",
        "year": 2018,
        "status": "watched",
        "rating": 8.5,
        "notes": "Alex Honnold climbing El Capitan without ropes. Genuinely terrifying.",
    },
    {
        "title": "Amy",
        "director": "Asif Kapadia",
        "genre": "Documentary",
        "year": 2015,
        "status": "want_to_watch",
        "rating": None,
        "notes": "A devastating portrait of Amy Winehouse told through archive footage.",
    },
]


def seed():
    create_db_and_tables()

    with Session(engine) as session:
        added = 0
        skipped = 0

        for data in MOVIES:
            # Avoid duplicates — skip if title already exists
            existing = session.exec(
                select(Movie).where(Movie.title == data["title"])
            ).first()

            if existing:
                print(f"  [SKIP]  '{data['title']}' already exists.")
                skipped += 1
                continue

            movie = Movie(
                title=data["title"],
                director=data["director"],
                genre=data["genre"],
                year=data["year"],
                status=data["status"],
                rating=data.get("rating"),
                notes=data.get("notes"),
            )
            session.add(movie)
            print(f"  [ADD]   '{data['title']}' ({data['year']}) — {data['genre']}")
            added += 1

        session.commit()

    print(f"\n✅ Seeding complete: {added} added, {skipped} skipped.")


if __name__ == "__main__":
    seed()