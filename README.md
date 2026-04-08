# 🎓 Peblo Quiz Engine

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)
![Gemini](https://img.shields.io/badge/Gemini_API-Enabled-orange.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Local-blue.svg)

**Peblo Quiz Engine** is an AI-powered educational backend and interactive web platform that automatically converts your PDF learning materials into interactive, adaptive quizzes. 

## ✨ Key Features
- **Intelligent PDF Ingestion**: Extracts raw text from educational PDFs using `pdfplumber` and intelligently chunks it by topic and grade.
- **AI Question Generation**: Uses the **Google Gemini 1.5** model to generate non-trivial, curriculum-aligned questions (Multiple Choice, True/False, and Fill-in-the-blank).
- **Two-Pass Generation Algorithm**: Guarantees a sufficient pool of questions by automatically generating harder variants from the deepest PDF chunks if quotas aren't initially met.
- **Adaptive Difficulty Engine**: The `GET /quiz/next` engine dynamically evaluates a student's `correct_streak` and scales the next question's difficulty (`easy`, `medium`, or `hard`) in real-time.
- **Beautiful Frontend UI**: Comes shipped with a 4-phase interactive frontend (Upload -> Pipeline execution -> Adaptive Quiz -> Scoreboard) built with vanilla HTML/CSS/JS and served directly via FastAPI.

---

## 🛠️ Technology Stack
* **Backend:** FastAPI, Python, Pydantic
* **Database:** PostgreSQL, SQLAlchemy (ORM), Alembic (Migrations)
* **AI / Extraction:** Google Gemini (`google-generativeai`), `pdfplumber`
* **Frontend:** Vanilla HTML, CSS (`Syne` and `DM Sans` fonts), Vanilla JavaScript

---

## 🚀 Quick Setup

### 1. Prerequisites
- Python 3.10 or higher
- A local PostgreSQL database running on port `5436` (or updated in your `.env`)

### 2. Environment & Dependencies
Initialize a virtual environment and install dependencies:
```bash
python -m venv venv
# Windows
.\venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Environment Variables
Create a `.env` file in the root directory:
```env
GEMINI_API_KEY=your_google_gemini_api_key
DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5436/peblo_db
APP_ENV=development
```

### 4. Run the Engine
Start up the Uvicorn ASGI server:
```bash
uvicorn app.main:app --reload
```
---

## 💡 Navigating the App
Once the server is running on `http://127.0.0.1:8000`:
- **Web UI:** Go to [`http://127.0.0.1:8000/ui`](http://127.0.0.1:8000/ui) to drag-and-drop a PDF and take a quiz.
- **Interactive API Docs:** Go to [`http://127.0.0.1:8000/docs`](http://127.0.0.1:8000/docs) to explore the Swagger dashboard.

---

## 📡 API Reference

| Endpoint | Method | Description |
|---|---|---|
| `/ingest` | `POST` | Uploads a `.pdf` file, parses its text, and registers chunks into the database. Returns a `source_id`. |
| `/quiz/generate-quiz` | `POST` | Takes a `source_id` and prompts Gemini to build questions covering contextually relevant concepts. |
| `/quiz` | `GET` | Fetches a paginated list of generated questions. Filterable by `topic`, `subject`, and `difficulty`. |
| `/quiz/next` | `GET` | **(Adaptive)** Passes a `student_id` and returns the next appropriate question catered to their current difficulty tier. |
| `/answer/submit-answer` | `POST` | Submits an answer. Evaluates correctness, adjust difficulty modifiers, and alters the student's next question state. |
