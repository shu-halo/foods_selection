import uuid
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base


class DailyQuote(Base):
    __tablename__ = "daily_quotes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    quote_text: Mapped[str] = mapped_column(String(500), nullable=False)
    source: Mapped[str] = mapped_column(String(100), nullable=True)
    suitable_season: Mapped[str] = mapped_column(String(5), nullable=False, default="通用")
    date: Mapped[str] = mapped_column(String(10), unique=True, nullable=True)
