from pydantic import BaseModel

class SubmitAnswerRequest(BaseModel):
    student_id: str
    question_id: str
    selected_answer: str

class SubmitAnswerResponse(BaseModel):
    student_id: str
    question_id: str
    is_correct: bool
    correct_answer: str
    previous_difficulty: str
    new_difficulty: str
    message: str
