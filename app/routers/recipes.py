"""Recipe CRUD routes."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Recipe, Ingredient, MeasuredIngredient
from app.schemas import RecipeCreate, RecipeUpdate, RecipeResponse
from app.auth import get_current_user

router = APIRouter(prefix="/recipes", tags=["recipes"])


@router.post("", response_model=RecipeResponse, status_code=status.HTTP_201_CREATED)
def create_recipe(
    recipe: RecipeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new recipe."""
    # Create recipe
    db_recipe = Recipe(
        name=recipe.name,
        servings=recipe.servings,
        serving_size=recipe.serving_size,
        method=recipe.method,
        category=recipe.category,
        notes=recipe.notes,
        user_id=current_user.id
    )
    db.add(db_recipe)
    db.flush()

    # Create measured ingredients
    for measured_ingredient in recipe.measured_ingredients:
        # Check if ingredient exists, create if not
        db_ingredient = db.query(Ingredient).filter(
            Ingredient.id == measured_ingredient.ingredient_id
        ).first()
        if not db_ingredient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Ingredient with id {measured_ingredient.ingredient_id} not found"
            )
        
        db_measured_ingredient = MeasuredIngredient(
            ingredient_id=measured_ingredient.ingredient_id,
            amount=measured_ingredient.amount,
            unit=measured_ingredient.unit,
            recipe_id=db_recipe.id
        )
        db.add(db_measured_ingredient)

    db.commit()
    db.refresh(db_recipe)
    return db_recipe


@router.get("", response_model=List[RecipeResponse])
def read_recipes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all recipes for the current user."""
    recipes = db.query(Recipe).filter(Recipe.user_id == current_user.id).offset(skip).limit(limit).all()
    return recipes


@router.get("/{recipe_id}", response_model=RecipeResponse)
def read_recipe(
    recipe_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific recipe by ID."""
    recipe = db.query(Recipe).filter(
        Recipe.id == recipe_id,
        Recipe.user_id == current_user.id
    ).first()
    if recipe is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipe not found"
        )
    return recipe


@router.put("/{recipe_id}", response_model=RecipeResponse)
def update_recipe(
    recipe_id: int,
    recipe_update: RecipeUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a recipe."""
    db_recipe = db.query(Recipe).filter(
        Recipe.id == recipe_id,
        Recipe.user_id == current_user.id
    ).first()
    if db_recipe is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipe not found"
        )

    # Update fields
    update_data = recipe_update.model_dump(exclude_unset=True, exclude={"measured_ingredients"})
    for field, value in update_data.items():
        setattr(db_recipe, field, value)

    # Update measured ingredients if provided
    if recipe_update.measured_ingredients is not None:
        # Delete existing measured ingredients
        db.query(MeasuredIngredient).filter(
            MeasuredIngredient.recipe_id == recipe_id
        ).delete()
        
        # Create new measured ingredients
        for measured_ingredient in recipe_update.measured_ingredients:
            db_ingredient = db.query(Ingredient).filter(
                Ingredient.id == measured_ingredient.ingredient_id
            ).first()
            if not db_ingredient:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Ingredient with id {measured_ingredient.ingredient_id} not found"
                )
            
            db_measured_ingredient = MeasuredIngredient(
                ingredient_id=measured_ingredient.ingredient_id,
                amount=measured_ingredient.amount,
                unit=measured_ingredient.unit,
                recipe_id=recipe_id
            )
            db.add(db_measured_ingredient)

    db.commit()
    db.refresh(db_recipe)
    return db_recipe


@router.delete("/{recipe_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_recipe(
    recipe_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a recipe."""
    db_recipe = db.query(Recipe).filter(
        Recipe.id == recipe_id,
        Recipe.user_id == current_user.id
    ).first()
    if db_recipe is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recipe not found"
        )
    db.delete(db_recipe)
    db.commit()
    return None
