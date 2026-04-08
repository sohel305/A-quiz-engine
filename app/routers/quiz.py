from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional

from sqlalchemy.sql.expression import func

from app.database import get_db
from app.models import Source, Chunk, Question, StudentDifficulty, StudentAnswer
from app.schemas.quiz import GenerateQuizRequest, GenerateQuizResponse, QuestionResponse, QuizListResponse
from app.services.llm_service import generate_questions_from_chunk, generate_question_id

router = APIRouter(prefix="/quiz", tags=["Quiz"])

@router.post("/generate-quiz", response_model=GenerateQuizResponse)
def generate_quiz(request: GenerateQuizRequest, db: Session = Depends(get_db)):
    source = db.query(Source).filter(Source.source_id == request.source_id).first()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
        
    try:
        chunks = db.query(Chunk).filter(Chunk.source_id == request.source_id).all()
        if not chunks:
            raise HTTPException(status_code=404, detail="No chunks found for this source")
            
        if request.regenerate:
            # Delete existing questions linked to these chunks
            chunk_ids = [c.chunk_id for c in chunks]
            db.query(Question).filter(Question.chunk_id.in_(chunk_ids)).delete(synchronize_session=False)
            db.commit()
            
        generated_questions = []
        for chunk in chunks:
            # Convert SQLAlchemy model to dict for the LLM service
            chunk_dict = {
                "chunk_id": chunk.chunk_id,
                "content": chunk.content,
                "grade": chunk.grade,
                "subject": chunk.subject,
                "topic": chunk.topic
            }
            
            new_questions_data = generate_questions_from_chunk(chunk_dict)
            
            for q_data in new_questions_data:
                existing_count = db.query(Question).count()
                q_id = generate_question_id(existing_count)
                
                new_question = Question(
                    question_id=q_id,
                    chunk_id=chunk.chunk_id,
                    question_text=q_data["question_text"],
                    question_type=q_data["question_type"],
                    options=q_data.get("options"),
                    correct_answer=q_data["correct_answer"],
                    difficulty=q_data.get("difficulty", "easy"),
                    topic=q_data.get("topic", chunk.topic)
                )
                db.add(new_question)
                # Need to flush to ensure the count is updated correctly for the next iteration if using dynamic ids based on count
                db.flush() 
                
                generated_questions.append(QuestionResponse(
                    question_id=new_question.question_id,
                    question_text=new_question.question_text,
                    question_type=new_question.question_type,
                    options=new_question.options,
                    correct_answer=new_question.correct_answer,
                    difficulty=new_question.difficulty,
                    topic=new_question.topic,
                    chunk_id=new_question.chunk_id
                ))
                
        db.commit()

        # Second pass if not enough questions
        if len(generated_questions) < 60:
            large_chunks = sorted(chunks, key=lambda c: len(c.content), reverse=True)[:5]
            for chunk in large_chunks:
                chunk_dict = {
                    "chunk_id": chunk.chunk_id,
                    "content": chunk.content,
                    "grade": chunk.grade,
                    "subject": chunk.subject,
                    "topic": chunk.topic,
                    "difficulty_focus": "hard"  # second pass focuses on harder questions
                }
                new_questions_data = generate_questions_from_chunk(chunk_dict)
                for q_data in new_questions_data:
                    # Skip if exact same question_text already exists
                    exists = db.query(Question).filter(
                        Question.question_text == q_data["question_text"]
                    ).first()
                    if exists:
                        continue
                    
                    existing_count = db.query(Question).count()
                    q_id = generate_question_id(existing_count)
                    
                    new_question = Question(
                        question_id=q_id,
                        chunk_id=chunk.chunk_id,
                        question_text=q_data["question_text"],
                        question_type=q_data["question_type"],
                        options=q_data.get("options"),
                        correct_answer=q_data["correct_answer"],
                        difficulty="hard",
                        topic=q_data.get("topic", chunk.topic)
                    )
                    db.add(new_question)
                    db.flush()
                    
                    generated_questions.append(QuestionResponse(
                        question_id=new_question.question_id,
                        question_text=new_question.question_text,
                        question_type=new_question.question_type,
                        options=new_question.options,
                        correct_answer=new_question.correct_answer,
                        difficulty=new_question.difficulty,
                        topic=new_question.topic,
                        chunk_id=new_question.chunk_id
                    ))
            db.commit()
        
        return GenerateQuizResponse(
            source_id=request.source_id,
            total_questions_generated=len(generated_questions),
            questions=generated_questions,
            message="Quiz questions successfully generated."
        )
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("", response_model=QuizListResponse)
def get_quiz(
    topic: Optional[str] = Query(None),
    difficulty: Optional[str] = Query(None),
    subject: Optional[str] = Query(None),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(Question)
    
    if topic:
        query = query.filter(Question.topic == topic)
    if difficulty:
        query = query.filter(Question.difficulty == difficulty)
        
    if subject:
        # Join with Chunk to filter by subject
        query = query.join(Chunk, Question.chunk_id == Chunk.chunk_id).filter(Chunk.subject == subject)
        
    questions = query.limit(limit).all()
    
    question_responses = [
        QuestionResponse(
            question_id=q.question_id,
            question_text=q.question_text,
            question_type=q.question_type,
            options=q.options,
            correct_answer=q.correct_answer,
            difficulty=q.difficulty,
            topic=q.topic,
            chunk_id=q.chunk_id
        ) for q in questions
    ]
    
    return QuizListResponse(
        total=len(question_responses),
        questions=question_responses
    )

@router.get("/next")
def get_next_question(student_id: str, db: Session = Depends(get_db)):
    # Get student's current difficulty
    student_diff = db.query(StudentDifficulty).filter(
        StudentDifficulty.student_id == student_id
    ).first()
    
    current_difficulty = student_diff.current_difficulty if student_diff else "easy"
    
    # Get already answered question IDs for this student
    answered_ids = db.query(StudentAnswer.question_id).filter(
        StudentAnswer.student_id == student_id
    ).all()
    answered_ids = [a[0] for a in answered_ids]
    
    # First try exact difficulty match, excluding answered questions
    question = db.query(Question).filter(
        Question.difficulty == current_difficulty,
        ~Question.question_id.in_(answered_ids)
    ).order_by(func.random()).first()
    
    # Fallback: if no questions at this difficulty, try any unanswered question
    if not question:
        question = db.query(Question).filter(
            ~Question.question_id.in_(answered_ids)
        ).order_by(func.random()).first()
    
    # All questions answered
    if not question:
        return {"done": True, "message": "Quiz completed!"}
    
    return {
        "done": False,
        "question": {
            "question_id": question.question_id,
            "question_text": question.question_text,
            "question_type": question.question_type,
            "options": question.options,
            "correct_answer": question.correct_answer,
            "difficulty": question.difficulty,
            "topic": question.topic,
            "chunk_id": question.chunk_id
        },
        "current_difficulty": current_difficulty
    }
