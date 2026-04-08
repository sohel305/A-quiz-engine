# Peblo Quiz Engine

## Overview
Peblo Quiz Engine is an AI-powered educational backend and interactive web interface that automatically generates adaptive quizzes from PDF learning materials. It uses the Google Gemini API to extract factual context from PDFs and generates multiple-choice, true/false, and fill-in-the-blank questions. The system features an adaptive difficulty engine that adjusts question difficulty (easy, medium, hard) in real-time based on the student's performance.

## Setup

1. **Prerequisites**
   - Python 3.10+
   - PostgreSQL running locally (the app expects port `5436` by default, but you can configure this in your `.env`)

2. **Virtual Environment**
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On Mac/Linux:
   source venv/bin/activate
   ```

3. **Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables**
   Create a `.env` file in the root directory:
   ```env
   DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5436/peblo_quiz
   GEMINI_API_KEY=your_google_gemini_api_key_here
   ```

## Running the app

Start the FastAPI application with Uvicorn:
```bash
uvicorn app.main:app --reload
```

By default, the server will start at `http://127.0.0.1:8000`.

- **Web UI:** Access the interactive frontend at `http://127.0.0.1:8000/ui`
- **Swagger Docs:** View and test the API directly at `http://127.0.0.1:8000/docs`

## API Endpoints

### 1. Ingestion
- `POST /ingest`
  Upload a PDF file. The engine will extract the text, split it into manageable chunks, and return a `source_id`.

### 2. Quiz Generation
- `POST /quiz/generate-quiz`
  Pass the `source_id` to prompt Gemini to generate an array of questions (MCQ, True/False, and Fill-in-the-blank) at varying difficulties. If less than 60 questions are generated, a second pass operates on larger chunks to generate harder questions.

### 3. Fetching Questions
- `GET /quiz`
  Fetch a paginated list of generated questions, filterable by topic, subject, or difficulty.
- `GET /quiz/next`
  **Adaptive Endpoint**: Pass `student_id` to get the next unanswered question tailored to their current difficulty tier (calculated by their correct/incorrect streak).

### 4. Answering
- `POST /answer/submit-answer`
  Submit `student_id`, `question_id`, and `selected_answer`. The endpoint evaluates correctness, applies the adaptive difficulty algorithm (modifying their current streak), and returns whether they were correct along with their updated difficulty level.
