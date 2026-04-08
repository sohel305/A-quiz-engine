from datetime import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class StudentAnswer(Base):
    __tablename__ = "student_answers"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(String, nullable=False)
    question_id = Column(String, ForeignKey("questions.question_id"), nullable=False)
    selected_answer = Column(String, nullable=False)
    is_correct = Column(Boolean, nullable=False)
    difficulty_at_attempt = Column(String, nullable=False)
    submitted_at = Column(DateTime, default=datetime.utcnow)

    question = relationship("Question", back_populates="answers")

class StudentDifficulty(Base):
    __tablename__ = "student_difficulty"

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(String, unique=True, nullable=False)
    current_difficulty = Column(String, nullable=False, default="easy")
    correct_streak = Column(Integer, default=0)
    incorrect_streak = Column(Integer, default=0)
    updated_at = Column(DateTime, default=datetime.utcnow)
