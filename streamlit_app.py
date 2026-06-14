import os
import streamlit as st
import httpx
from dotenv import load_dotenv

# Set page configuration
st.set_page_config(
    page_title="CineSphere - AI Movie Watchlist",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load environment variables
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
dotenv_path = os.path.join(os.path.dirname(BASE_DIR), "backend", ".env")
load_dotenv(dotenv_path)

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

# Custom Premium Styling (Glassmorphism & Neon Theme)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

/* Apply font */
html, body, [class*="css"], .stMarkdown {
    font-family: 'Outfit', sans-serif;
}

/* Glassmorphic card styling */
.glass-card {
    background: rgba(255, 255, 255, 0.03);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-radius: 16px;
    border: 1px solid rgba(255, 255, 255, 0.07);
    padding: 24px;
    margin-bottom: 20px;
    box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
    transition: all 0.3s cubic-bezier(0.25, 0.8, 0.25, 1);
}
.glass-card:hover {
    border: 1px solid rgba(0, 255, 136, 0.25);
    box-shadow: 0 12px 40px 0 rgba(0, 255, 136, 0.08);
    transform: translateY(-3px);
}

/* AI Recommendation Card styling */
.ai-card {
    background: rgba(127, 0, 255, 0.03);
    border: 1px solid rgba(127, 0, 255, 0.15);
    border-radius: 16px;
    padding: 20px;
    margin-bottom: 15px;
    box-shadow: 0 4px 24px 0 rgba(127, 0, 255, 0.1);
    transition: all 0.3s ease;
}
.ai-card:hover {
    border: 1px solid rgba(255, 0, 127, 0.4);
    box-shadow: 0 8px 32px 0 rgba(255, 0, 127, 0.15);
}

/* Custom Gradient Titles */
.gradient-title {
    background: linear-gradient(45deg, #00ff88 0%, #00b7ff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 800;
    font-size: 3rem;
    margin-bottom: 5px;
    letter-spacing: -0.5px;
}
.gradient-subtitle {
    background: linear-gradient(45deg, #ff007f 0%, #7f00ff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 700;
    font-size: 1.8rem;
    margin-top: 10px;
}

/* Status Badges */
.status-badge {
    padding: 6px 14px;
    border-radius: 30px;
    font-size: 0.75rem;
    font-weight: 700;
    display: inline-block;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}
.badge-watched {
    background-color: rgba(0, 255, 136, 0.12);
    color: #00ff88;
    border: 1px solid rgba(0, 255, 136, 0.25);
}
.badge-want {
    background-color: rgba(0, 183, 255, 0.12);
    color: #00b7ff;
    border: 1px solid rgba(0, 183, 255, 0.25);
}

/* Metrics Dashboard grid */
.metric-container {
    display: flex;
    justify-content: space-between;
    gap: 15px;
    margin-bottom: 25px;
}
.metric-box {
    flex: 1;
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    padding: 16px;
    text-align: center;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
}
.metric-num {
    font-size: 2.2rem;
    font-weight: 800;
    color: #00ff88;
}
.metric-label {
    font-size: 0.8rem;
    color: #8c8c8c;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    margin-top: 4px;
}

/* Adjust Streamlit default spacing */
div.block-container {
    padding-top: 2rem;
}
</style>
""", unsafe_allow_html=True)

# Helper function to query backend with error management
def api_request(method: str, path: str, json_data=None, params=None):
    url = f"{API_URL}{path}"
    try:
        with httpx.Client() as client:
            if method == "GET":
                response = client.get(url, params=params)
            elif method == "POST":
                response = client.post(url, json=json_data)
            elif method == "PUT":
                response = client.put(url, json=json_data)
            elif method == "DELETE":
                response = client.delete(url)
            
            if response.status_code in [200, 201, 204]:
                return response.json() if response.status_code != 204 else True
            else:
                st.error(f"API Error ({response.status_code}): {response.text}")
                return None
    except Exception as e:
        st.session_state.api_active = False
        return None

# Check backend status on load
if "api_active" not in st.session_state:
    st.session_state.api_active = True

try:
    # Quick probe of the backend stats to check status
    probe = httpx.get(f"{API_URL}/movies/stats", timeout=1.5)
    if probe.status_code == 200:
        st.session_state.api_active = True
    else:
        st.session_state.api_active = False
except Exception:
    st.session_state.api_active = False

# Render API Offline notice
if not st.session_state.api_active:
    st.markdown("<h1 class='gradient-title'>CineSphere</h1>", unsafe_allow_html=True)
    st.error("🔌 Unable to connect to the backend server.")
    st.markdown(
        f"""
        Please make sure your FastAPI server is running at **{API_URL}**.
        
        To launch it, open your terminal and run:
        ```bash
        # Make sure your virtual env is active
        uvicorn backend.main:app --reload
        ```
        """
    )
    if st.button("Retry Connection 🔄"):
        st.rerun()
    st.stop()

# ==========================================
# SIDEBAR: MOVIE MANAGEMENT & AI SUGGESTIONS
# ==========================================

with st.sidebar:
    st.markdown("<h2 class='gradient-subtitle' style='margin-top:0;'>🎬 Add to Watchlist</h2>", unsafe_allow_html=True)
    
    with st.form("add_movie_form", clear_on_submit=True):
        title = st.text_input("Movie Title", placeholder="e.g. Inception")
        director = st.text_input("Director", placeholder="e.g. Christopher Nolan")
        
        genre_options = [
            "Action", "Sci-Fi", "Comedy", "Drama", "Horror", "Romance", 
            "Thriller", "Adventure", "Fantasy", "Animation", "Mystery", "Documentary"
        ]
        genre = st.selectbox("Genre", options=genre_options)
        
        # slider for release year
        year = st.slider("Release Year", min_value=1888, max_value=2028, value=2024)
        
        status_option = st.selectbox(
            "Watch Status",
            options=["want_to_watch", "watched"],
            format_func=lambda x: "Want to Watch" if x == "want_to_watch" else "Watched"
        )
        
        # Rating is only selected if status is watched (handled inside form logic or simple input)
        rating = st.slider("Rating (1-10)", min_value=1, max_value=10, value=8, help="Only applies if watched")
        
        submitted = st.form_submit_button("Add Movie 🍿")
        if submitted:
            if not title or not director:
                st.error("Title and Director are required fields.")
            else:
                payload = {
                    "title": title,
                    "director": director,
                    "genre": genre,
                    "year": year,
                    "status": status_option,
                    "rating": rating if status_option == "watched" else None
                }
                res = api_request("POST", "/movies", json_data=payload)
                if res:
                    st.toast(f"Successfully added '{title}'!", icon="✅")
                    st.rerun()

    # Edit / Update Movie toggle
    st.markdown("---")
    st.markdown("<h3 class='gradient-subtitle' style='font-size:1.3rem; margin-top:5px;'>⚙️ Edit Existing</h3>", unsafe_allow_html=True)
    
    enable_edit = st.checkbox("Enable Edit Mode")
    if enable_edit:
        # Load all movies for dropdown selector
        all_m = api_request("GET", "/movies")
        if all_m:
            movie_options = {f"{m['title']} ({m['year']})": m for m in all_m}
            selected_movie_name = st.selectbox("Select Movie to Edit", options=list(movie_options.keys()))
            
            if selected_movie_name:
                selected_movie = movie_options[selected_movie_name]
                
                with st.form("edit_movie_form"):
                    edit_title = st.text_input("Title", value=selected_movie["title"])
                    edit_director = st.text_input("Director", value=selected_movie["director"])
                    edit_genre = st.selectbox(
                        "Genre", 
                        options=genre_options, 
                        index=genre_options.index(selected_movie["genre"]) if selected_movie["genre"] in genre_options else 0
                    )
                    edit_year = st.slider("Release Year", min_value=1888, max_value=2028, value=selected_movie["year"])
                    edit_status = st.selectbox(
                        "Status",
                        options=["want_to_watch", "watched"],
                        index=0 if selected_movie["status"] == "want_to_watch" else 1,
                        format_func=lambda x: "Want to Watch" if x == "want_to_watch" else "Watched"
                    )
                    edit_rating = st.slider(
                        "Rating (1-10)", 
                        min_value=1, 
                        max_value=10, 
                        value=selected_movie["rating"] if selected_movie["rating"] else 8
                    )
                    
                    update_submitted = st.form_submit_button("Save Changes 💾")
                    if update_submitted:
                        payload = {
                            "title": edit_title,
                            "director": edit_director,
                            "genre": edit_genre,
                            "year": edit_year,
                            "status": edit_status,
                            "rating": edit_rating if edit_status == "watched" else None
                        }
                        res = api_request("PUT", f"/movies/{selected_movie['id']}", json_data=payload)
                        if res:
                            st.toast(f"Updated '{edit_title}'!", icon="✅")
                            st.rerun()

# ==========================================
# MAIN PAGE LAYOUT & STATS
# ==========================================

# Headers
st.markdown("<h1 class='gradient-title'>CineSphere</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #8c8c8c; font-size:1.15rem; margin-top:-5px; margin-bottom: 25px;'>Your AI-Enhanced Cinematic Watchlist & Recommendation Studio</p>", unsafe_allow_html=True)

# Fetch current statistics
stats = api_request("GET", "/movies/stats")
if stats:
    avg_rating_display = f"★ {stats['average_rating']}" if stats["average_rating"] is not None else "N/A"
    st.markdown(
        f"""
        <div class="metric-container">
            <div class="metric-box">
                <div class="metric-num">{stats['total_movies']}</div>
                <div class="metric-label">Total Movies</div>
            </div>
            <div class="metric-box">
                <div class="metric-num" style="color: #00ff88;">{stats['watched']}</div>
                <div class="metric-label">Watched</div>
            </div>
            <div class="metric-box">
                <div class="metric-num" style="color: #00b7ff;">{stats['want_to_watch']}</div>
                <div class="metric-label">Want to Watch</div>
            </div>
            <div class="metric-box">
                <div class="metric-num" style="color: #ffcc00;">{avg_rating_display}</div>
                <div class="metric-label">Average Rating</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

# Filter & Search layout
col_search, col_filter = st.columns([2.5, 1])

with col_search:
    search_query = st.text_input("🔍 Search movies, directors, or genres...", placeholder="Type to search in real time...")

with col_filter:
    filter_val = st.selectbox(
        "Filter Watchlist",
        options=["All Movies", "Watched", "Want to Watch"]
    )

# Fetch watchlist based on filter & search inputs
if search_query:
    watchlist = api_request("GET", "/movies/search", params={"query": search_query})
else:
    if filter_val == "Watched":
        watchlist = api_request("GET", "/movies/status/watched")
    elif filter_val == "Want to Watch":
        watchlist = api_request("GET", "/movies/status/want_to_watch")
    else:
        watchlist = api_request("GET", "/movies")

# ==========================================
# MOVIE WATCHLIST GRID DISPLAY
# ==========================================

st.markdown("<h2 class='gradient-subtitle' style='font-size:1.6rem; margin-bottom: 20px;'>🍿 My Watchlist</h2>", unsafe_allow_html=True)

if not watchlist:
    st.info("Your watchlist is empty or no movies match your criteria. Add movies in the sidebar or try the AI Recommendation generator below!")
else:
    # Display in a clean, responsive card grid
    grid_cols = 3
    for i in range(0, len(watchlist), grid_cols):
        chunk = watchlist[i:i+grid_cols]
        cols = st.columns(grid_cols)
        for idx, movie in enumerate(chunk):
            with cols[idx]:
                # Style class definitions
                status_class = "badge-watched" if movie["status"] == "watched" else "badge-want"
                status_label = "Watched" if movie["status"] == "watched" else "Want to Watch"
                rating_str = f"★ {movie['rating']}/10" if movie["status"] == "watched" and movie["rating"] else "Not Rated"
                
                # Render HTML card
                st.markdown(
                    f"""
                    <div class="glass-card">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <span class="status-badge {status_class}">{status_label}</span>
                            <span style="color: #ffcc00; font-weight:600; font-size:0.9rem;">{rating_str}</span>
                        </div>
                        <h3 style="margin-top: 15px; margin-bottom: 5px; color: #fff; font-size:1.35rem; font-weight:700;">{movie['title']}</h3>
                        <p style="margin: 0; color: #8c8c8c; font-size: 0.95rem;">Directed by <b>{movie['director']}</b></p>
                        <p style="margin: 8px 0 0 0; color: #555; font-size: 0.85rem;">Genre: {movie['genre']} &nbsp;|&nbsp; Year: {movie['year']}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
                # Interactive Actions beneath the card
                c_act1, c_act2 = st.columns(2)
                with c_act1:
                    if movie["status"] == "want_to_watch":
                        if st.button("Mark Watched ✓", key=f"watched_btn_{movie['id']}", use_container_width=True):
                            # Transition status to watched
                            api_request("PUT", f"/movies/{movie['id']}", json_data={"status": "watched", "rating": 8})
                            st.toast(f"Marked '{movie['title']}' as watched!", icon="🍿")
                            st.rerun()
                    else:
                        # Allow rating modification in place
                        current_rating = int(movie["rating"]) if movie["rating"] is not None else 8
                        # Rating selectbox
                        new_r = st.selectbox(
                            "Change Rating",
                            options=list(range(1, 11)),
                            index=current_rating - 1,
                            key=f"rate_{movie['id']}",
                            label_visibility="collapsed"
                        )
                        if new_r != movie["rating"]:
                            api_request("PUT", f"/movies/{movie['id']}", json_data={"rating": new_r})
                            st.toast(f"Rating updated to {new_r}!", icon="⭐")
                            st.rerun()
                with c_act2:
                    if st.button("Delete 🗑️", key=f"del_btn_{movie['id']}", use_container_width=True, type="secondary"):
                        api_request("DELETE", f"/movies/{movie['id']}")
                        st.toast(f"Removed '{movie['title']}' from watchlist", icon="🗑️")
                        st.rerun()

# ==========================================
# AI MOVIE RECOMMENDATIONS
# ==========================================

st.markdown("---")
st.markdown("<h2 class='gradient-subtitle' style='font-size:2rem; margin-top:20px; margin-bottom:15px;'>🤖 Groq AI Recommendation Engine</h2>", unsafe_allow_html=True)
st.markdown("<p style='color: #8c8c8c; font-size:0.95rem; margin-top:-10px; margin-bottom:20px;'>Select genres to receive personalized movie suggestions from Llama-3.3 on Groq Cloud.</p>", unsafe_allow_html=True)

ai_genres = st.multiselect(
    "Select Genres for Recommendation",
    options=["Action", "Sci-Fi", "Comedy", "Drama", "Horror", "Romance", "Thriller", "Adventure", "Fantasy", "Mystery"],
    default=["Sci-Fi", "Action"]
)

if st.button("Generate AI Movie Suggestions ✨", type="primary"):
    if not ai_genres:
        st.warning("Please choose at least one genre to help the recommendation engine.")
    else:
        with st.spinner("Analyzing taste patterns and calling Groq LLM..."):
            suggestions_res = api_request("POST", "/movies/suggest", json_data={"genres": ai_genres})
            
            if suggestions_res and "recommendations" in suggestions_res:
                st.session_state.ai_suggestions = suggestions_res["recommendations"]
                st.success("Analysis complete! Movie options generated below.")
            else:
                st.error("Failed to generate AI recommendations. Check backend log for details.")

# Display AI Suggestions (if present in session state)
if "ai_suggestions" in st.session_state and st.session_state.ai_suggestions:
    st.markdown("<h3 style='font-size:1.3rem; margin-top:15px; margin-bottom:15px; color:#fff;'>Suggested Movie Selections:</h3>", unsafe_allow_html=True)
    
    col_s1, col_s2, col_s3 = st.columns(3)
    cols_ref = [col_s1, col_s2, col_s3]
    
    for idx, movie_rec in enumerate(st.session_state.ai_suggestions):
        with cols_ref[idx]:
            st.markdown(
                f"""
                <div class="ai-card">
                    <h4 style="margin: 0 0 5px 0; color:#fff; font-size: 1.15rem; font-weight:700;">{movie_rec['title']}</h4>
                    <p style="margin:0; font-size:0.85rem; color:#8c8c8c;">Directed by: {movie_rec['director']}</p>
                    <p style="margin:5px 0; font-size:0.8rem; color:#ff007f; font-weight:600;">Genre: {movie_rec.get('genre', 'N/A')} &nbsp;|&nbsp; Year: {movie_rec.get('year', 'N/A')}</p>
                    <p style="margin: 10px 0 0 0; font-size:0.9rem; color:#d1d1d1; font-style:italic; line-height:1.4;">"{movie_rec['reason']}"</p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            # Button to add movie directly
            btn_label = f"Add '{movie_rec['title']}' to Watchlist"
            if st.button("Add to List ➕", key=f"add_rec_{idx}", use_container_width=True):
                payload = {
                    "title": movie_rec["title"],
                    "director": movie_rec["director"],
                    "genre": movie_rec.get("genre", "Unknown"),
                    "year": int(movie_rec.get("year", 2024)),
                    "status": "want_to_watch",
                    "rating": None
                }
                added_movie = api_request("POST", "/movies", json_data=payload)
                if added_movie:
                    st.toast(f"Added '{movie_rec['title']}' to your want to watch list!", icon="🍿")
                    # Clear suggestions after successful add to prevent double clicks and trigger refresh
                    st.session_state.ai_suggestions = [m for m in st.session_state.ai_suggestions if m["title"] != movie_rec["title"]]
                    st.rerun()
