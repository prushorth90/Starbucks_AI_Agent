# Vibe & Weather Drink Curator

A lightweight Starbucks drink recommender that uses your **mood text** + **current local weather** to suggest 1–3 drinks from a static curated menu.

## Requirements
- Node.js 18+
- Python 3.11+
- (Optional) An OpenWeatherMap API key

## Backend (FastAPI)

### Setup
From the repo root:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e .
```

Create `backend/.env`:

```bash
cp .env.example .env
# By default the backend uses deterministic dummy weather.
# To use real weather instead:
# 1) set USE_DUMMY_WEATHER=false
# 2) set OPENWEATHER_API_KEY=...
```

### Run
```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

## Frontend (React + MUI)

### Setup
```bash
cd frontend
npm install
```

### Run
```bash
cd frontend
npm run dev
```

Then open the URL printed by Vite (usually http://localhost:5173).

## API

`POST http://localhost:8000/api/recommend`

Example:
```json
{
  "location_query": "Seattle, WA",
  "mood_text": "I'm feeling sluggish and need to study"
}
```
