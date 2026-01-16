# Recipes and Meals API

A FastAPI application for managing recipes and meals/holidays with user authentication.

## Features

- User authentication (registration and login with JWT tokens)
- CRUD operations for Recipes
- CRUD operations for Meals/Holidays
- Ingredient management
- Measured ingredients (ingredient + amount + unit)
- User-specific data isolation

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. (Optional) Create a `.env` file for configuration:
```
DATABASE_URL=sqlite:///./recipes.db
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXIRE_MINUTES=30
```

## Running the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`
Interactive API documentation at `http://localhost:8000/docs`

## API Endpoints

### Authentication
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login and get access token

### Ingredients
- `POST /ingredients` - Create a new ingredient
- `GET /ingredients` - Get all ingredients
- `GET /ingredients/{id}` - Get a specific ingredient

### Recipes
- `POST /recipes` - Create a new recipe (requires authentication)
- `GET /recipes` - Get all recipes for current user (requires authentication)
- `GET /recipes/{id}` - Get a specific recipe (requires authentication)
- `PUT /recipes/{id}` - Update a recipe (requires authentication)
- `DELETE /recipes/{id}` - Delete a recipe (requires authentication)

### Meals
- `POST /meals` - Create a new meal/holiday (requires authentication)
- `GET /meals` - Get all meals for current user (requires authentication)
- `GET /meals/{id}` - Get a specific meal (requires authentication)
- `PUT /meals/{id}` - Update a meal (requires authentication)
- `DELETE /meals/{id}` - Delete a meal (requires authentication)

## Data Models

### User
- Email (unique)
- Hashed password

### Ingredient
- Name (unique)

### Measured Ingredient
- Ingredient reference
- Amount
- Unit

### Recipe
- Name
- Servings
- Serving size
- Method
- Category
- Notes
- Measured ingredients (list)

### Meal/Holiday
- Name
- Time of year
- Description
- Notes
- Recipes (list)

## Authentication

All recipe and meal endpoints require authentication. Include the JWT token in the Authorization header:

```
Authorization: Bearer <token>
```

## Example Usage

1. Register a user:
```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "securepassword"}'
```

2. Login:
```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "securepassword"}'
```

3. Create an ingredient:
```bash
curl -X POST "http://localhost:8000/ingredients" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "Flour"}'
```

4. Create a recipe:
```bash
curl -X POST "http://localhost:8000/recipes" \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Chocolate Cake",
    "servings": 8,
    "serving_size": "1 slice",
    "method": "Mix ingredients and bake",
    "category": "Dessert",
    "measured_ingredients": [
      {
        "ingredient_id": 1,
        "amount": 200,
        "unit": "grams"
      }
    ]
  }'
```
