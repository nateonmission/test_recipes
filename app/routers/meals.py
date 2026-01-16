"""Meal/Holiday CRUD routes."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Meal, Recipe
from app.schemas import MealCreate, MealUpdate, MealResponse
from app.auth import get_current_user

router = APIRouter(prefix="/meals", tags=["meals"])


@router.post("", response_model=MealResponse, status_code=status.HTTP_201_CREATED)
def create_meal(
    meal: MealCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new meal/holiday."""
    # Verify all recipes exist and belong to the user
    recipes = db.query(Recipe).filter(
        Recipe.id.in_(meal.recipe_ids),
        Recipe.user_id == current_user.id
    ).all()
    
    if len(recipes) != len(meal.recipe_ids):
        found_ids = {recipe.id for recipe in recipes}
        missing_ids = set(meal.recipe_ids) - found_ids
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Recipes with ids {missing_ids} not found or don't belong to user"
        )

    # Create meal
    db_meal = Meal(
        name=meal.name,
        time_of_year=meal.time_of_year,
        description=meal.description,
        notes=meal.notes,
        user_id=current_user.id
    )
    db.add(db_meal)
    db.flush()

    # Associate recipes with meal
    db_meal.recipes = recipes

    db.commit()
    db.refresh(db_meal)
    return db_meal


@router.get("", response_model=List[MealResponse])
def read_meals(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all meals for the current user."""
    meals = db.query(Meal).filter(Meal.user_id == current_user.id).offset(skip).limit(limit).all()
    return meals


@router.get("/{meal_id}", response_model=MealResponse)
def read_meal(
    meal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific meal by ID."""
    meal = db.query(Meal).filter(
        Meal.id == meal_id,
        Meal.user_id == current_user.id
    ).first()
    if meal is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meal not found"
        )
    return meal


@router.put("/{meal_id}", response_model=MealResponse)
def update_meal(
    meal_id: int,
    meal_update: MealUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a meal."""
    db_meal = db.query(Meal).filter(
        Meal.id == meal_id,
        Meal.user_id == current_user.id
    ).first()
    if db_meal is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meal not found"
        )

    # Update fields
    update_data = meal_update.model_dump(exclude_unset=True, exclude={"recipe_ids"})
    for field, value in update_data.items():
        setattr(db_meal, field, value)

    # Update recipes if provided
    if meal_update.recipe_ids is not None:
        recipes = db.query(Recipe).filter(
            Recipe.id.in_(meal_update.recipe_ids),
            Recipe.user_id == current_user.id
        ).all()
        
        if len(recipes) != len(meal_update.recipe_ids):
            found_ids = {recipe.id for recipe in recipes}
            missing_ids = set(meal_update.recipe_ids) - found_ids
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Recipes with ids {missing_ids} not found or don't belong to user"
            )
        
        db_meal.recipes = recipes

    db.commit()
    db.refresh(db_meal)
    return db_meal


@router.delete("/{meal_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_meal(
    meal_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a meal."""
    db_meal = db.query(Meal).filter(
        Meal.id == meal_id,
        Meal.user_id == current_user.id
    ).first()
    if db_meal is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Meal not found"
        )
    db.delete(db_meal)
    db.commit()
    return None
