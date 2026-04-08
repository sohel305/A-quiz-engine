from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Question, StudentAnswer, StudentDifficulty
from app.schemas.answer import SubmitAnswerRequest, SubmitAnswerResponse
from app.services.adaptive import calculate_new_difficulty, evaluate_answer

router = APIRouter(prefix="/answer", tags=["Answers"])

@router.post("/submit-answer", response_model=SubmitAnswerResponse)
def submit_answer(request: SubmitAnswerRequest, db: Session = Depends(get_db)):
    try:
        # Fetch the question
        question = db.query(Question).filter(Question.question_id == request.question_id).first()
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
            
        is_correct = evaluate_answer(request.selected_answer, question.correct_answer)
        
        # Fetch or create StudentDifficulty
        student_diff = db.query(StudentDifficulty).filter(StudentDifficulty.student_id == request.student_id).first()
        if not student_diff:
            student_diff = StudentDifficulty(
                student_id=request.student_id,
                current_difficulty="easy",
                correct_streak=0,
                incorrect_streak=0
            )
            db.add(student_diff)
            db.flush()
            
        previous_difficulty = student_diff.current_difficulty
        
        # Calculate new difficulty
        new_difficulty, new_correct_streak, new_incorrect_streak = calculate_new_difficulty(
            current_difficulty=previous_difficulty,
            is_correct=is_correct,
            correct_streak=student_diff.correct_streak,
            incorrect_streak=student_diff.incorrect_streak
        )
        
        # Record the answer
        student_answer = StudentAnswer(
            student_id=request.student_id,
            question_id=request.question_id,
            selected_answer=request.selected_answer,
            is_correct=is_correct,
            difficulty_at_attempt=previous_difficulty
        )
        db.add(student_answer)
        
        # Update StudentDifficulty
        student_diff.current_difficulty = new_difficulty
        student_diff.correct_streak = new_correct_streak
        student_diff.incorrect_streak = new_incorrect_streak
        student_diff.updated_at = datetime.utcnow()
        
        db.commit()
        
        # Build success/failure message
        if is_correct:
            message = "Correct! Keep it up!"
        else:
            message = f"Incorrect. The correct answer is {question.correct_answer}"
            
        if previous_difficulty != new_difficulty:
            message += f" Difficulty adjusted to {new_difficulty}."
            
        return SubmitAnswerResponse(
            student_id=request.student_id,
            question_id=request.question_id,
            is_correct=is_correct,
            correct_answer=question.correct_answer,
            previous_difficulty=previous_difficulty,
            new_difficulty=new_difficulty,
            message=message
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
