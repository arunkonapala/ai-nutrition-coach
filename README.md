# 🥗 NourishBot — AI Nutrition Coach (Claude + Angular)

A full-stack AI nutrition coach: snap a photo of your meal (or your fridge), and a pipeline of **Claude Opus 4.8** agents analyzes it — returning a structured nutrient breakdown with health coaching, or recipe ideas built from the ingredients you actually have.

> ⚠️ **Disclaimer:** Educational project. Nutritional estimates are approximate; consult a qualified nutritionist or healthcare provider for dietary or medical guidance.

## 🧠 How it works

Two workflows, each a sequence of specialized Claude agent calls with **schema-enforced structured outputs** (Pydantic + `messages.parse`):

```
                        ┌──────────────────────────────────────────────┐
  📷 meal photo    ──▶  │  Analysis: Nutrition Analyst (vision)        │ ──▶ dish, per-item calories,
     + dietary notes    │  claude-opus-4-8 + structured output          │     macros, vitamins/minerals,
                        └──────────────────────────────────────────────┘     health eval, coaching tips

                        ┌──────────────────────┐   ┌───────────────────┐
  📷 fridge photo  ──▶  │ Ingredient Detective │──▶│    Recipe Chef    │ ──▶ 2-3 recipes with steps,
     + restrictions     │ (vision + filtering) │   │  (text, creative) │     difficulty, time, and
                        └──────────────────────┘   └───────────────────┘     small shopping additions
```

- **Backend** — FastAPI (`backend/`): image validation, base64 encoding, agent orchestration, typed error handling for rate limits / connection failures
- **Frontend** — Angular 20 (`frontend/`): drag-and-drop photo upload with preview, dietary restrictions input, workflow toggle, results dashboard (macro cards, vitamin/mineral tables, recipe cards)
- **Model** — `claude-opus-4-8` with adaptive thinking and vision input; every agent's output is validated against a Pydantic schema, so the UI renders typed data, never scraped markdown

## 🚀 Running it

### 1. Backend

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # then add your ANTHROPIC_API_KEY (platform.claude.com)
uvicorn main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm start                   # dev server on http://localhost:4200, /api proxied to :8000
```

Open **http://localhost:4200**, upload a food photo, pick a workflow, and hit Analyze.

## 📝 What I built / changed

- Rebuilt IBM's NourishBot lab (Gradio + watsonx Llama 3.2 Vision + CrewAI/Granite) as a modern full stack: **FastAPI + Anthropic SDK** backend and **Angular 20** frontend
- Replaced prompt-formatted text outputs with **Claude structured outputs** — the API returns validated JSON matching Pydantic schemas end to end
- Collapsed the CrewAI orchestration into an explicit, debuggable sequential agent pipeline (vision → filtering → generation)
- Environment-based secret management; image type/size validation; typed API error mapping (429/502/503)

## 🙏 Attribution

Inspired by an IBM Skills Network lab ("Building your own AI Nutrition Coach"). Re-architected from scratch for the Anthropic Claude API with an Angular UI.

## 📄 License

MIT — see [LICENSE](LICENSE).
