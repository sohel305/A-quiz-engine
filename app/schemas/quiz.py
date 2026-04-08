from pydantic import BaseModel
from typing import Optional, List

class GenerateQuizRequest(BaseModel):
    source_id: str
    regenerate: bool = False

class QuestionResponse(BaseModel):
    question_id: str
    question_text: str
    question_type: str
    options: Optional[List[str]] = None
    correct_answer: str
    difficulty: str
    topic: Optional[str] = None
    chunk_id: str

class GenerateQuizResponse(BaseModel):
    source_id: str
    total_questions_generated: int
    questions: List[QuestionResponse]
    message: str

class QuizListResponse(BaseModel):
    total: int
    questions: List[QuestionResponse]
