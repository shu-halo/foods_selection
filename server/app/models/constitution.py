import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, Float, ForeignKey, DateTime, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class ConstitutionType(Base):
    __tablename__ = "constitution_types"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    characteristics: Mapped[str] = mapped_column(String(1000), nullable=True)
    care_principles: Mapped[str] = mapped_column(String(1000), nullable=True)

    questions = relationship("ConstitutionQuestion", back_populates="constitution_type", cascade="all, delete-orphan")


class ConstitutionQuestion(Base):
    __tablename__ = "constitution_questions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    type_id: Mapped[str] = mapped_column(String(36), ForeignKey("constitution_types.id", ondelete="CASCADE"), nullable=False)
    question_text: Mapped[str] = mapped_column(String(500), nullable=False)
    options: Mapped[dict] = mapped_column(JSON, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    constitution_type = relationship("ConstitutionType", back_populates="questions")


class ConstitutionAssessment(Base):
    __tablename__ = "constitution_assessments"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    type_id: Mapped[str] = mapped_column(String(36), ForeignKey("constitution_types.id", ondelete="CASCADE"), nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    assessed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="constitution_assessments")
    constitution_type = relationship("ConstitutionType")
