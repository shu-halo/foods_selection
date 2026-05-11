from pydantic import BaseModel, ConfigDict


class IngredientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    category: str
    calories_per_100g: float
    protein: float
    fat: float
    carbs: float


class HerbResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    nature: str
    flavor: str
    meridian: str | None = None
    efficacy: str | None = None
    max_daily_g: float
    contraindications: list | None = None


class RecipeIngredientResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    ingredient: IngredientResponse | None = None
    amount_g: float


class RecipeHerbResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    herb: HerbResponse | None = None
    amount_g: float


class RecipeStep(BaseModel):
    step: int
    description: str
    duration: int | None = None


class RecipeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    description: str | None = None
    calories: int
    cooking_time: int
    difficulty: str
    steps: list[dict] | None = None
    efficacy: list | None = None
    suitable_syndromes: list | None = None
    contraindications: list | None = None
    image_url: str | None = None
    popularity: int
    season: str
    meal_type: str
    recipe_ingredients: list[RecipeIngredientResponse] | None = None
    recipe_herbs: list[RecipeHerbResponse] | None = None
    ingredients: list[RecipeIngredientResponse] | None = None
    herbs: list[RecipeHerbResponse] | None = None


class RecipeListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    description: str | None = None
    calories: int
    cooking_time: int
    difficulty: str
    season: str
    meal_type: str
    popularity: int
    efficacy: list | None = None


class RecipeCreate(BaseModel):
    name: str
    description: str | None = None
    calories: int = 0
    cooking_time: int = 30
    difficulty: str = "简单"
    steps: list[dict] | None = None
    efficacy: list[str] | None = None
    suitable_syndromes: list[str] | None = None
    contraindications: list[str] | None = None
    image_url: str | None = None
    season: str = "通用"
    meal_type: str = "午餐"
    ingredients: list[dict] | None = None
    herbs: list[dict] | None = None


class RecipeUpdate(RecipeCreate):
    is_published: bool | None = None


class IngredientCreate(BaseModel):
    name: str
    category: str
    calories_per_100g: float = 0
    protein: float = 0
    fat: float = 0
    carbs: float = 0


class HerbCreate(BaseModel):
    name: str
    nature: str
    flavor: str
    meridian: str | None = None
    efficacy: str | None = None
    max_daily_g: float = 30
    contraindications: list[str] | None = None
