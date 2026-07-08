"""NourishBot agents — sequential Claude calls with structured outputs.

Three logical agents (mirroring the original lab's CrewAI design), each a
Claude Opus 4.8 call with its own system prompt and Pydantic-enforced output:

  Analysis workflow:  Nutrition Analyst (vision) -> NutrientAnalysis
  Recipe workflow:    Ingredient Detective (vision) -> DetectedIngredients
                      Recipe Chef (text)           -> RecipeSuggestions
"""

import os

import anthropic

from schemas import DetectedIngredients, NutrientAnalysis, RecipeSuggestions

MODEL = "claude-opus-4-8"

DISCLAIMER = (
    "The nutritional information and calorie estimates provided are approximate "
    "and based on general food data. Actual values may vary depending on portion "
    "size, specific ingredients, preparation methods, and individual variation. "
    "For precise dietary advice or medical guidance, consult a qualified "
    "nutritionist or healthcare provider."
)

_client: anthropic.Anthropic | None = None


def get_client() -> anthropic.Anthropic:
    """Lazily construct the Anthropic client so imports work without a key."""
    global _client
    if _client is None:
        if not os.getenv("ANTHROPIC_API_KEY"):
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Create a key at "
                "https://platform.claude.com/ and put it in backend/.env"
            )
        _client = anthropic.Anthropic()
    return _client


def _image_block(image_b64: str, media_type: str) -> dict:
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": media_type, "data": image_b64},
    }


def run_nutrition_analyst(image_b64: str, media_type: str, dietary_notes: str) -> NutrientAnalysis:
    """Agent 1 (analysis workflow): analyze a meal photo into a structured nutrient report."""
    notes = dietary_notes.strip() or "none provided"
    response = get_client().messages.parse(
        model=MODEL,
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=(
            "You are an expert nutritionist. Analyze the food in the image: identify "
            "each item with portion size and calories, estimate totals, break down "
            "macronutrients, notable vitamins and minerals, and evaluate the meal's "
            "healthiness in one paragraph. Tailor coaching tips to the user's dietary "
            "notes. Be realistic about portion estimation uncertainty."
        ),
        messages=[{
            "role": "user",
            "content": [
                _image_block(image_b64, media_type),
                {"type": "text", "text": f"Analyze this meal. My dietary notes: {notes}."},
            ],
        }],
        output_format=NutrientAnalysis,
    )
    return response.parsed_output


def run_ingredient_detective(image_b64: str, media_type: str, dietary_restrictions: str) -> DetectedIngredients:
    """Agent 2 (recipe workflow, step 1): detect ingredients and filter by dietary restrictions."""
    restrictions = dietary_restrictions.strip() or "none"
    response = get_client().messages.parse(
        model=MODEL,
        max_tokens=2048,
        thinking={"type": "adaptive"},
        system=(
            "You are an ingredient-detection specialist. Identify every usable food "
            "ingredient visible in the image (e.g. fridge contents or raw ingredients). "
            "Then remove any that conflict with the user's dietary restrictions, listing "
            "the removed ones under `excluded` so the user can see the filtering."
        ),
        messages=[{
            "role": "user",
            "content": [
                _image_block(image_b64, media_type),
                {"type": "text", "text": f"Detect the ingredients. Dietary restrictions: {restrictions}."},
            ],
        }],
        output_format=DetectedIngredients,
    )
    return response.parsed_output


def run_recipe_chef(detected: DetectedIngredients, dietary_restrictions: str) -> RecipeSuggestions:
    """Agent 3 (recipe workflow, step 2): suggest recipes from the filtered ingredients."""
    restrictions = dietary_restrictions.strip() or "none"
    ingredients = ", ".join(detected.ingredients) or "nothing usable detected"
    response = get_client().messages.parse(
        model=MODEL,
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=(
            "You are a creative home-cooking chef. Suggest 2-3 realistic recipes the "
            "user can make primarily from the ingredients they already have, honoring "
            "their dietary restrictions. Prefer simple techniques; only add small "
            "pantry staples under `shopping_additions` when truly needed."
        ),
        messages=[{
            "role": "user",
            "content": (
                f"Available ingredients: {ingredients}.\n"
                f"Dietary restrictions: {restrictions}.\n"
                "What can I cook?"
            ),
        }],
        output_format=RecipeSuggestions,
    )
    return response.parsed_output
