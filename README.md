<<<<<<< HEAD
# Skip-Conditioned Adaptive Diversity Control for Short-Video Recommendation

Interactive research demonstration platform implementing our exact short-video recommendation methodology from `sadproject.ipynb` (Kwai26 dataset).

## Research Methodology Preserved Verbatim

1. **Candidate Generation (`app/recommendation/candidate_generation.py`):** Popularity-based Top-500 candidate pool excluding previously watched items.
2. **Relevance Scoring (`app/recommendation/relevance.py`):**
   - `Popularity_score(v) = interaction_count(v) / max_pop`
   - `Relevance(u, v) = 0.9 * CF_score(u, v) + 0.1 * Popularity_score(v)` (popularity fallback for cold-start users with empty history)
3. **Adaptive User Signals (`app/recommendation/user_signals.py`):**
   - `watch_ratio = playing_time_ms / duration_ms`
   - `skip_severity = 1.0 - min(watch_ratio, 1.0)`
   - Trailing window `W = 5`: `Q(u)` = mean recent skip severity; `H(u)` = pairwise category match ratio (`Q=0.5, H=0.5` at cold start; `H=1.0` after 1 item).
4. **Adaptive Gamma Controller (`app/recommendation/adaptive_controller.py`):**
   - **Multiplicative (Default):** `g_old(Q,H) = sigmoid(2QH - 1)`, `gamma_old = 0.1 + 0.6 * g_old(Q,H)`
   - **Additive (Experimental Comparison):** `g_add(Q,H) = sigmoid(Q + H - 1)`, `gamma_add = 0.1 + 0.6 * g_add(Q,H)`
5. **Category-Overlap-Penalty Reranking (`app/recommendation/reranking.py`):**
   - `Score(v) = (1 - gamma) * Rel(v) - gamma * CategoryPenalty(v)` (MMR-inspired category-overlap-penalty reranker selecting Top-5).

## Offline Pipeline vs. Live Platform Differences (Research Integrity Disclosure)

- **Media Catalog:** The `Kwai26` dataset (`kwai26_100k.csv`) contains anonymized `photo_id` integers with no playable video URLs. The live application seeds a separate licensed/open sample video catalog (`seed_service.py`) tagged with Kwai26 category IDs (`mmu_primary_tag_id`) and explicitly marks every video as demonstration media.
- **Offline Metrics Separation:** Verified Kwai26 experimental metrics are stored read-only in `backend/artifacts/offline_metrics.json` and displayed separately from live interaction statistics.
- **Skip Detection Rule:** Unstarted impressions never count as skips. Clicking **Skip** or advancing after playback starts with `watch_ratio < 0.30` records `event_type = "skipped"`. Duplicate clicks are blocked via `client_event_id` idempotency keys.

---

## Local Development Setup

### 1. Backend (FastAPI)
```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```
- Swagger API Docs: `http://localhost:8000/docs`

### 2. Run Unit & Integration Tests
```bash
cd backend
pytest -v
```

### 3. Database Migrations (PostgreSQL)
```bash
cd backend
# Set DATABASE_URL in .env to your PostgreSQL connection string
alembic upgrade head
```

### 4. Frontend (React + Vite + Tailwind)
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
- Frontend URL: `http://localhost:5173`

### 5. Optional: Build Kwai26 Offline Research Artifacts
```bash
cd backend
python scripts/build_kwai26_artifacts.py --csv /path/to/kwai26_100k.csv --out artifacts/kwai26_stats.json
```

---

## Deployment Guide

### Backend + PostgreSQL (Render)
1. Push repository to GitHub.
2. On Render, select **New → Blueprint** and connect the repo (`render.yaml` auto-provisions FastAPI + managed PostgreSQL).
3. Update `CORS_ORIGINS` to your deployed Vercel frontend URL.

### Frontend (Vercel)
1. Import the repository on Vercel with **Root Directory** set to `frontend`.
2. Add environment variable `VITE_API_BASE_URL=https://your-render-backend.onrender.com`.
3. Deploy (`vercel.json` handles SPA routing).
=======
# skip-conditioned-adaptive-diversity-platform-for-short-video-recommendation-system
>>>>>>> fb8e538297ec4d8edbb4be1407f6adec8d78668e
