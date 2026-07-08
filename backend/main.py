"""NourishBot API — FastAPI backend for the AI Nutrition Coach.

Endpoints:
  POST /api/analyze   multipart: image + dietary_restrictions + workflow
                      workflow="analysis" -> nutrient breakdown
                      workflow="recipe"   -> ingredient detection + recipes
  GET  /api/health    liveness probe

Run:  uvicorn main:app --reload --port 8000
"""

import base64

from dotenv import load_dotenv

load_dotenv()  # must run before agents reads ANTHROPIC_API_KEY

import anthropic
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware

import agents
from schemas import AnalysisResponse, RecipeResponse

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/gif", "image/webp"}
MAX_IMAGE_BYTES = 10 * 1024 * 1024  # 10 MB

app = FastAPI(title="NourishBot API", version="1.0.0")

# The Angular dev server proxies /api, but allow direct calls too.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "model": agents.MODEL}


@app.post("/api/analyze")
async def analyze(
    image: UploadFile = File(...),
    dietary_restrictions: str = Form(""),
    workflow: str = Form("analysis"),
):
    if workflow not in ("analysis", "recipe"):
        raise HTTPException(status_code=422, detail="workflow must be 'analysis' or 'recipe'")
    if image.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported image type '{image.content_type}'. Use JPEG, PNG, GIF, or WebP.",
        )

    raw = await image.read()
    if len(raw) > MAX_IMAGE_BYTES:
        raise HTTPException(status_code=413, detail="Image larger than 10 MB")
    image_b64 = base64.b64encode(raw).decode("utf-8")

    try:
        if workflow == "analysis":
            result = agents.run_nutrition_analyst(image_b64, image.content_type, dietary_restrictions)
            return AnalysisResponse(result=result, disclaimer=agents.DISCLAIMER)

        detected = agents.run_ingredient_detective(image_b64, image.content_type, dietary_restrictions)
        recipes = agents.run_recipe_chef(detected, dietary_restrictions)
        return RecipeResponse(detected=detected, result=recipes, disclaimer=agents.DISCLAIMER)

    except RuntimeError as e:  # missing API key
        raise HTTPException(status_code=503, detail=str(e))
    except anthropic.RateLimitError:
        raise HTTPException(status_code=429, detail="Claude API rate limit hit — retry shortly")
    except anthropic.APIStatusError as e:
        raise HTTPException(status_code=502, detail=f"Claude API error ({e.status_code}): {e.message}")
    except anthropic.APIConnectionError:
        raise HTTPException(status_code=502, detail="Could not reach the Claude API — check your network")
