import uuid
from sqlalchemy import String, Float, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class Herb(Base):
    __tablename__ = "herbs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    nature: Mapped[str] = mapped_column(String(5), nullable=False)
    flavor: Mapped[str] = mapped_column(String(5), nullable=False)
    meridian: Mapped[str] = mapped_column(String(200), nullable=True)
    efficacy: Mapped[str] = mapped_column(String(500), nullable=True)
    max_daily_g: Mapped[float] = mapped_column(Float, nullable=False, default=30)
    contraindications: Mapped[dict] = mapped_column(JSON, nullable=True)

    recipe_herbs = relationship("RecipeHerb", back_populates="herb", cascade="all, delete-orphan")
