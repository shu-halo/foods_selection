import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, Float, ForeignKey, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class SyndromeType(Base):
    __tablename__ = "syndrome_types"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=True)
    care_recommendations: Mapped[str] = mapped_column(String(1000), nullable=True)

    rules = relationship("SyndromeRule", back_populates="syndrome_type", cascade="all, delete-orphan")


class SyndromeRule(Base):
    __tablename__ = "syndrome_rules"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    syndrome_type_id: Mapped[str] = mapped_column(String(36), ForeignKey("syndrome_types.id", ondelete="CASCADE"), nullable=False)
    symptom_id: Mapped[str] = mapped_column(String(36), ForeignKey("symptoms.id", ondelete="CASCADE"), nullable=False)
    question_id: Mapped[str] = mapped_column(String(36), ForeignKey("symptom_questions.id", ondelete="SET NULL"), nullable=True)
    rule_type: Mapped[str] = mapped_column(String(15), nullable=False)
    weight: Mapped[float] = mapped_column(Float, default=1.0)
    condition_group: Mapped[int] = mapped_column(Integer, default=0)

    syndrome_type = relationship("SyndromeType", back_populates="rules")
    symptom = relationship("Symptom")


class DiagnosisRecord(Base):
    __tablename__ = "diagnosis_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    symptom_id: Mapped[str] = mapped_column(String(36), ForeignKey("symptoms.id", ondelete="SET NULL"), nullable=True)
    syndrome_type_id: Mapped[str] = mapped_column(String(36), ForeignKey("syndrome_types.id", ondelete="SET NULL"), nullable=True)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    max_score: Mapped[float] = mapped_column(Float, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, nullable=False)
    matched_rules: Mapped[dict] = mapped_column(JSON, nullable=True)
    answers_detail: Mapped[dict] = mapped_column(JSON, nullable=True)
    explanation: Mapped[str] = mapped_column(String(1000), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="diagnosis_records")
    syndrome_type = relationship("SyndromeType")
