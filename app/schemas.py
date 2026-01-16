"""Pydantic schemas for request/response validation."""
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime


# Authentication Schemas
class UserCreate(BaseModel):
    """Schema for user registration."""
    email: EmailStr
    password: str


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class Token(BaseModel):
    """Schema for authentication token."""
    access_token: str
    token_type: str


class UserResponse(BaseModel):
    """Schema for user response."""
    id: int
    email: str
    is_active: bool

    class Config:
        from_attributes = True


# Ingredient Schemas
class IngredientBase(BaseModel):
    """Base schema for ingredient."""
    name: str


class IngredientCreate(IngredientBase):
    """Schema for creating an ingredient."""
    pass


class IngredientResponse(IngredientBase):
    """Schema for ingredient response."""
    id: int

    class Config:
        from_attributes = True


# Measured Ingredient Schemas
class MeasuredIngredientBase(BaseModel):
    """Base schema for measured ingredient."""
    ingredient_id: int
    amount: float
    unit: str


class MeasuredIngredientCreate(MeasuredIngredientBase):
    """Schema for creating a measured ingredient."""
    pass


class MeasuredIngredientResponse(MeasuredIngredientBase):
    """Schema for measured ingredient response."""
    id: int
    ingredient: IngredientResponse

    class Config:
        from_attributes = True


# Recipe Schemas
class RecipeBase(BaseModel):
    """Base schema for recipe."""
    name: str
    servings: int
    serving_size: str
    method: str
    category: str
    notes: Optional[str] = None


class RecipeCreate(RecipeBase):
    """Schema for creating a recipe."""
    measured_ingredients: List[MeasuredIngredientCreate]


class RecipeUpdate(BaseModel):
    """Schema for updating a recipe."""
    name: Optional[str] = None
    servings: Optional[int] = None
    serving_size: Optional[str] = None
    method: Optional[str] = None
    category: Optional[str] = None
    notes: Optional[str] = None
    measured_ingredients: Optional[List[MeasuredIngredientCreate]] = None


class RecipeResponse(RecipeBase):
    """Schema for recipe response."""
    id: int
    measured_ingredients: List[MeasuredIngredientResponse]
    user_id: int

    class Config:
        from_attributes = True


# Meal Schemas
class MealBase(BaseModel):
    """Base schema for meal/holiday."""
    name: str
    time_of_year: str
    description: str
    notes: Optional[str] = None


class MealCreate(MealBase):
    """Schema for creating a meal."""
    recipe_ids: List[int]


class MealUpdate(BaseModel):
    """Schema for updating a meal."""
    name: Optional[str] = None
    time_of_year: Optional[str] = None
    description: Optional[str] = None
    notes: Optional[str] = None
    recipe_ids: Optional[List[int]] = None


class MealResponse(MealBase):
    """Schema for meal response."""
    id: int
    recipes: List[RecipeResponse]
    user_id: int

    class Config:
        from_attributes = True
