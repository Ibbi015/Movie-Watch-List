# 🎬 Movie Watchlist System

A full-stack Movie Watchlist application built with **FastAPI** (backend), **SQLModel** (SQLite ORM), **Groq API** (Llama-3 LLM for AI suggestions), and **Streamlit** (interactive web interface).

---

## 🏗️ Project Structure
```text
movie-watchlist/
├── backend/
│   ├── main.py              # FastAPI app + endpoints
│   ├── schemas.py          # SQLModel + Pydantic models
│   ├── database.py         # SQLModel database engine + session management
│   ├── requirements.txt    # Python dependencies
│   └── .env                # App configuration & Groq API Key
├── frontend/
│   └── streamlit_app.py    # Streamlit premium interface
└── README.md
```

---

## 🛠️ Setup Instructions

### 1. Create and Activate Virtual Environment
Navigate to the project root and run:
```bash
python -m venv venv
# On Windows (PowerShell):
venv\Scripts\Activate.ps1
# On Linux/macOS:
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r backend/requirements.txt
```

### 3. Setup Environment Variables
1. Edit the `backend/.env` file.
2. Provide your **Groq API Key**:
   ```env
   GROQ_API_KEY=gsk_...
   API_URL=http://127.0.0.1:8000
   ```

---

## ▶️ Running the Application

### 1. Start the FastAPI Backend
From the root or `backend` folder, run:
```bash
uvicorn backend.main:app --reload
```
- Interactive Swagger API docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 2. Start the Streamlit Frontend
In a new terminal window (with virtual environment active):
```bash
streamlit run frontend/streamlit_app.py
```
- App dashboard: [http://localhost:8501](http://localhost:8501)
