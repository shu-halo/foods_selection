import uuid
from sqlalchemy import String, Integer, Float, Boolean, JSON, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class Recipe(Base):
    __tablename__ = "recipes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=True)
    calories: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    cooking_time: Mapped[int] = mapped_column(Integer, nullable=False, default=30)
    difficulty: Mapped[str] = mapped_column(String(10), nullable=False, default="简单")
    steps: Mapped[dict] = mapped_column(JSON, nullable=True)
    efficacy: Mapped[dict] = mapped_column(JSON, nullable=True)
    suitable_syndromes: Mapped[dict] = mapped_column(JSON, nullable=True)
    contraindications: Mapped[dict] = mapped_column(JSON, nullable=True)
    image_url: Mapped[str] = mapped_column(String(500), nullable=True)
    popularity: Mapped[int] = mapped_column(Integer, default=0)
    season: Mapped[str] = mapped_column(String(5), nullable=False, default="通用")
    meal_type: Mapped[str] = mapped_column(String(5), nullable=False, default="午餐")
    is_published: Mapped[bool] = mapped_column(Boolean, default=True)

    recipe_ingredients = relationship("RecipeIngredient", back_populates="recipe", cascade="all, delete-orphan")
    recipe_herbs = relationship("RecipeHerb", back_populates="recipe", cascade="all, delete-orphan")


class RecipeIngredient(Base):
    __tablename__ = "recipe_ingredients"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    recipe_id: Mapped[str] = mapped_column(String(36), ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False)
    ingredient_id: Mapped[str] = mapped_column(String(36), ForeignKey("ingredients.id", ondelete="CASCADE"), nullable=False)
    amount_g: Mapped[float] = mapped_column(Float, nullable=False)

    recipe = relationship("Recipe", back_populates="recipe_ingredients")
    ingredient = relationship("Ingredient", back_populates="recipe_ingredients")


class RecipeHerb(Base):
    __tablename__ = "recipe_herbs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    recipe_id: Mapped[str] = mapped_column(String(36), ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False)
    herb_id: Mapped[str] = mapped_column(String(36), ForeignKey("herbs.id", ondelete="CASCADE"), nullable=False)
    amount_g: Mapped[float] = mapped_column(Float, nullable=False)

    recipe = relationship("Recipe", back_populates="recipe_herbs")
    herb = relationship("Herb", back_populates="recipe_herbs")
