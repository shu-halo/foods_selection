import uuid
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class UserDisease(Base):
    __tablename__ = "user_diseases"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    disease_name: Mapped[str] = mapped_column(String(100), nullable=False)
    disease_type: Mapped[str] = mapped_column(String(10), nullable=False)
    severity: Mapped[str] = mapped_column(String(10), nullable=False, default="low")
    notes: Mapped[str] = mapped_column(String(500), nullable=True)

    user = relationship("User", back_populates="diseases")


class UserPreference(Base):
    __tablename__ = "user_preferences"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    tastes: Mapped[str] = mapped_column(String(500), nullable=True)
    cuisines: Mapped[str] = mapped_column(String(500), nullable=True)
    excluded_ingredients: Mapped[str] = mapped_column(String(1000), nullable=True)

    user = relationship("User", back_populates="preferences")
