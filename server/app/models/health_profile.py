import uuid
from sqlalchemy import String, Integer, Float, Date, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class HealthProfile(Base):
    __tablename__ = "health_profiles"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    gender: Mapped[str] = mapped_column(String(6), nullable=True)
    birth_date: Mapped[str] = mapped_column(Date, nullable=True)
    height_cm: Mapped[float] = mapped_column(Float, nullable=True)
    weight_kg: Mapped[float] = mapped_column(Float, nullable=True)
    waist_cm: Mapped[float] = mapped_column(Float, nullable=True)
    activity_level: Mapped[int] = mapped_column(Integer, nullable=True)
    daily_calorie_target: Mapped[int] = mapped_column(Integer, nullable=True)
    constitution_type_id: Mapped[str] = mapped_column(String(36), ForeignKey("constitution_types.id", ondelete="SET NULL"), nullable=True)

    user = relationship("User", back_populates="health_profile")
    constitution_type = relationship("ConstitutionType")
