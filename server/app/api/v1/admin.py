from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import get_current_admin
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.recipe import RecipeResponse, RecipeCreate, RecipeUpdate, IngredientCreate, IngredientResponse, HerbCreate, HerbResponse
from app.schemas.syndrome import SyndromeTypeResponse
from app.services.admin_service import AdminService

router = APIRouter()


# ===== 药膳管理 =====
@router.get("/recipes")
async def admin_list_recipes(db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    recipes = await AdminService.list_recipes(db)
    return ApiResponse(data=recipes)


@router.post("/recipes")
async def admin_create_recipe(data: RecipeCreate, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    recipe = await AdminService.create_recipe(db, data.model_dump())
    await db.commit()
    return ApiResponse(data=recipe, message="药膳已创建")


@router.put("/recipes/{recipe_id}")
async def admin_update_recipe(recipe_id: str, data: RecipeUpdate, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    try:
        recipe = await AdminService.update_recipe(db, recipe_id, data.model_dump(exclude_none=True))
        await db.commit()
        return ApiResponse(data=recipe, message="药膳已更新")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/recipes/{recipe_id}")
async def admin_delete_recipe(recipe_id: str, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    await AdminService.delete_recipe(db, recipe_id)
    await db.commit()
    return ApiResponse(message="药膳已删除")


# ===== 药材管理 =====
@router.get("/herbs")
async def admin_list_herbs(db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    herbs = await AdminService.list_herbs(db)
    return ApiResponse(data=herbs)


@router.post("/herbs")
async def admin_create_herb(data: HerbCreate, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    herb = await AdminService.create_herb(db, data.model_dump())
    await db.commit()
    return ApiResponse(data=herb, message="药材已创建")


@router.put("/herbs/{herb_id}")
async def admin_update_herb(herb_id: str, data: HerbCreate, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    try:
        herb = await AdminService.update_herb(db, herb_id, data.model_dump(exclude_none=True))
        await db.commit()
        return ApiResponse(data=herb, message="药材已更新")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/herbs/{herb_id}")
async def admin_delete_herb(herb_id: str, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    await AdminService.delete_herb(db, herb_id)
    await db.commit()
    return ApiResponse(message="药材已删除")


# ===== 食材管理 =====
@router.get("/ingredients")
async def admin_list_ingredients(db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    ings = await AdminService.list_ingredients(db)
    return ApiResponse(data=ings)


@router.post("/ingredients")
async def admin_create_ingredient(data: IngredientCreate, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    ing = await AdminService.create_ingredient(db, data.model_dump())
    await db.commit()
    return ApiResponse(data=ing, message="食材已创建")


@router.put("/ingredients/{ingredient_id}")
async def admin_update_ingredient(ingredient_id: str, data: IngredientCreate, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    try:
        ing = await AdminService.update_ingredient(db, ingredient_id, data.model_dump(exclude_none=True))
        await db.commit()
        return ApiResponse(data=ing, message="食材已更新")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/ingredients/{ingredient_id}")
async def admin_delete_ingredient(ingredient_id: str, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    await AdminService.delete_ingredient(db, ingredient_id)
    await db.commit()
    return ApiResponse(message="食材已删除")


# ===== 证型管理 =====
@router.get("/syndromes")
async def admin_list_syndromes(db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    syndromes = await AdminService.list_syndromes(db)
    return ApiResponse(data=syndromes)


@router.post("/syndromes")
async def admin_create_syndrome(data: dict, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    s = await AdminService.create_syndrome(db, data)
    await db.commit()
    return ApiResponse(data=s, message="证型已创建")


@router.put("/syndromes/{syndrome_id}")
async def admin_update_syndrome(syndrome_id: str, data: dict, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    try:
        s = await AdminService.update_syndrome(db, syndrome_id, data)
        await db.commit()
        return ApiResponse(data=s, message="证型已更新")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/syndromes/{syndrome_id}")
async def admin_delete_syndrome(syndrome_id: str, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    await AdminService.delete_syndrome(db, syndrome_id)
    await db.commit()
    return ApiResponse(message="证型已删除")


# ===== 规则管理 =====
@router.get("/rules")
async def admin_list_rules(db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    rules = await AdminService.list_rules(db)
    return ApiResponse(data=rules)


@router.post("/rules")
async def admin_create_rule(data: dict, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    rule = await AdminService.create_rule(db, data)
    await db.commit()
    return ApiResponse(data=rule, message="规则已创建")


@router.put("/rules/{rule_id}")
async def admin_update_rule(rule_id: str, data: dict, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    try:
        rule = await AdminService.update_rule(db, rule_id, data)
        await db.commit()
        return ApiResponse(data=rule, message="规则已更新")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/rules/{rule_id}")
async def admin_delete_rule(rule_id: str, db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    await AdminService.delete_rule(db, rule_id)
    await db.commit()
    return ApiResponse(message="规则已删除")


# ===== 统计 =====
@router.get("/stats")
async def admin_stats(db: AsyncSession = Depends(get_db), _=Depends(get_current_admin)):
    stats = await AdminService.get_stats(db)
    return ApiResponse(data=stats)
