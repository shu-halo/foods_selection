import uuid
from sqlalchemy import String, Integer, Boolean, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class Symptom(Base):
    __tablename__ = "symptoms"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=True)
    icon: Mapped[str] = mapped_column(String(10), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    questions = relationship("SymptomQuestion", back_populates="symptom", cascade="all, delete-orphan")


class SymptomQuestion(Base):
    __tablename__ = "symptom_questions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    symptom_id: Mapped[str] = mapped_column(String(36), ForeignKey("symptoms.id", ondelete="CASCADE"), nullable=False)
    question_text: Mapped[str] = mapped_column(String(500), nullable=False)
    question_type: Mapped[str] = mapped_column(String(10), nullable=False)
    options: Mapped[dict] = mapped_column(JSON, nullable=True)
    next_question_id: Mapped[str] = mapped_column(String(36), ForeignKey("symptom_questions.id", ondelete="SET NULL"), nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    symptom = relationship("Symptom", back_populates="questions")
    next_question = relationship("SymptomQuestion", remote_side="SymptomQuestion.id", post_update=True)
