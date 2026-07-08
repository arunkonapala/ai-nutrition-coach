"""Pydantic schemas for NourishBot's structured outputs.

These mirror the shapes the original IBM lab produced (dish, nutrient
breakdown, vitamins/minerals, recipes) but are enforced end-to-end via
Claude's structured outputs instead of prompt-and-hope parsing.
"""

from typing import List, Optional

from pydantic import BaseModel, Field


# ---------- Analysis workflow ----------

class Vitamin(BaseModel):
    name: str = Field(description="Vitamin name, e.g. 'Vitamin C'")
    percentage_dv: str = Field(description="Approximate % daily value, e.g. '35%'")


class Mineral(BaseModel):
    name: str = Field(description="Mineral name, e.g. 'Iron'")
    amount: str = Field(description="Approximate amount, e.g. '2.5 mg'")


class FoodItem(BaseModel):
    name: str = Field(description="Identified food item")
    portion: str = Field(description="Estimated portion size, e.g. '6 oz'")
    calories: int = Field(description="Estimated calories for this item")


class NutrientBreakdown(BaseModel):
    protein: str = Field(description="Total protein, e.g. '38 g'")
    carbohydrates: str = Field(description="Total carbohydrates, e.g. '45 g'")
    fats: str = Field(description="Total fats, e.g. '18 g'")
    fiber: str = Field(description="Total fiber, e.g. '6 g'")
    vitamins: List[Vitamin] = Field(description="Notable vitamins present")
    minerals: List[Mineral] = Field(description="Notable minerals present")


class NutrientAnalysis(BaseModel):
    """Structured output of the Nutrition Analyst agent."""

    dish: str = Field(description="Name of the dish or meal identified")
    items: List[FoodItem] = Field(description="Each identified food item with portion and calories")
    total_calories: int = Field(description="Estimated total calories for the whole meal")
    nutrients: NutrientBreakdown
    health_evaluation: str = Field(description="One-paragraph evaluation of how healthy this meal is")
    coaching_tips: List[str] = Field(description="2-4 short, actionable tips tailored to the meal and the user's dietary notes")


# ---------- Recipe workflow ----------

class DetectedIngredients(BaseModel):
    """Structured output of the Ingredient Detective agent."""

    ingredients: List[str] = Field(description="All ingredients identified in the image")
    excluded: List[str] = Field(description="Ingredients removed because they conflict with the dietary restrictions (empty if none)")
    notes: str = Field(description="Short note on image quality or ambiguous items")


class Recipe(BaseModel):
    title: str = Field(description="Recipe name")
    difficulty: str = Field(description="'Easy', 'Medium', or 'Hard'")
    time_minutes: int = Field(description="Approximate total prep + cook time in minutes")
    ingredients: List[str] = Field(description="Ingredients with quantities")
    instructions: List[str] = Field(description="Numbered cooking steps")
    why_it_fits: str = Field(description="One sentence on why this recipe suits the detected ingredients and dietary needs")


class RecipeSuggestions(BaseModel):
    """Structured output of the Recipe Chef agent."""

    recipes: List[Recipe] = Field(description="2-3 recipe ideas")
    shopping_additions: List[str] = Field(description="Small pantry items the user may need to buy (empty if none)")


# ---------- API responses ----------

class AnalysisResponse(BaseModel):
    workflow: str = "analysis"
    result: NutrientAnalysis
    disclaimer: str


class RecipeResponse(BaseModel):
    workflow: str = "recipe"
    detected: DetectedIngredients
    result: RecipeSuggestions
    disclaimer: str
