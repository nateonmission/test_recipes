"""Database models."""
from sqlalchemy import Column, Integer, String, Float, Text, ForeignKey, Table, Boolean
from sqlalchemy.orm import relationship
from app.database import Base

# Association table for many-to-many relationship between Meals and Recipes
meal_recipe_association = Table(
    'meal_recipe',
    Base.metadata,
    Column('meal_id', Integer, ForeignKey('meals.id'), primary_key=True),
    Column('recipe_id', Integer, ForeignKey('recipes.id'), primary_key=True)
)


class User(Base):
    """User model for authentication."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)


class Ingredient(Base):
    """Ingredient model."""
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)

    measured_ingredients = relationship("MeasuredIngredient", back_populates="ingredient")


class MeasuredIngredient(Base):
    """Measured ingredient model (ingredient with amount and unit)."""
    __tablename__ = "measured_ingredients"

    id = Column(Integer, primary_key=True, index=True)
    ingredient_id = Column(Integer, ForeignKey("ingredients.id"), nullable=False)
    amount = Column(Float, nullable=False)
    unit = Column(String, nullable=False)
    recipe_id = Column(Integer, ForeignKey("recipes.id"), nullable=False)

    ingredient = relationship("Ingredient", back_populates="measured_ingredients")
    recipe = relationship("Recipe", back_populates="measured_ingredients")


class Recipe(Base):
    """Recipe model."""
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    servings = Column(Integer, nullable=False)
    serving_size = Column(String, nullable=False)
    method = Column(Text, nullable=False)
    category = Column(String, index=True, nullable=False)
    notes = Column(Text, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    user = relationship("User")
    measured_ingredients = relationship("MeasuredIngredient", back_populates="recipe", cascade="all, delete-orphan")
    meals = relationship("Meal", secondary=meal_recipe_association, back_populates="recipes")


class Meal(Base):
    """Meal/Holiday model."""
    __tablename__ = "meals"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    time_of_year = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    notes = Column(Text, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    user = relationship("User")
    recipes = relationship("Recipe", secondary=meal_recipe_association, back_populates="meals")
