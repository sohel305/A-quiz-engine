from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base

class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    question_id = Column(String, unique=True, nullable=False)
    chunk_id = Column(String, ForeignKey("chunks.chunk_id"), nullable=False)
    question_text = Column(Text, nullable=False)
    question_type = Column(String, nullable=False)
    options = Column(JSON, nullable=True)
    correct_answer = Column(String, nullable=False)
    difficulty = Column(String, nullable=False, default="easy")
    topic = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    chunk = relationship("Chunk", back_populates="questions")
    answers = relationship("StudentAnswer", back_populates="question")
