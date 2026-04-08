from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.database import engine, Base
from app.models import Source, Chunk, Question, StudentAnswer, StudentDifficulty

app = FastAPI(title="Peblo Quiz Engine")

@app.on_event("startup")
def on_startup():
    from app.database import engine, Base
    Base.metadata.create_all(bind=engine)

from app.routers.ingest import router as ingest_router
from app.routers.quiz import router as quiz_router
from app.routers.answer import router as answer_router

app.include_router(ingest_router)
app.include_router(quiz_router)
app.include_router(answer_router)

@app.get("/")
def health_check():
    return {"status": "ok", "message": "Peblo Quiz Engine is running"}

app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/ui")
def serve_ui():
    return FileResponse("app/static/index.html")
