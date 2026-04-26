# ClipMake

Generate viral vertical clips for TikTok / YouTube Shorts from long-form video (v1) and text (v2).

The pipeline is `ingest → transcribe → analyze → (user review) → track → render → publish`. An AWS Bedrock model produces a `ClipPlan` per clip (highlight window, subtitle style, crop strategy, etc.); the dashboard lets the user edit each plan before rendering.

## Layout

```
apps/api          FastAPI backend (jobs, ClipPlan CRUD, SSE progress)
apps/dashboard    React + Vite dashboard
packages/pipeline Pipeline stages, Pydantic models, RQ worker
infra             docker-compose, Dockerfile
data              Upload + per-job artifacts (gitignored)
```

## Stack

- **Backend:** Python 3.12, FastAPI, RQ + Redis, Pydantic v2, uv workspace
- **Pipeline:** faster-whisper, MediaPipe, ffmpeg-full, boto3 (Bedrock), ElevenLabs, fal.ai
- **Frontend:** React 18 + Vite + TypeScript, pnpm

## v1 scope

Type A (video → clips) end-to-end: upload → transcribe → Bedrock picks highlights → edit plans → render 9:16 with face-tracked crop + burned-in subtitles → local output.

Out of scope for v1: fal.ai AI video, dopamine b-roll, object detection, narrator voice modes (uses original audio), auth.

## Run locally

```bash
# one-time
uv sync
cd apps/dashboard && pnpm install && cd -

# start redis (docker or local)
docker run -d --name clipmake-redis -p 6379:6379 redis:7-alpine

# terminals
uv run uvicorn api.main:app --reload --app-dir apps/api --port 8000
uv run python -m pipeline.worker
cd apps/dashboard && pnpm dev
```

Or via docker-compose:

```bash
docker compose -f infra/docker-compose.yml up --build
```

Dashboard: http://localhost:5173 — API: http://localhost:8000

## Status

Skeleton: directory structure, Pydantic models, stage stubs, job runner, FastAPI endpoints, dashboard with job list + ClipPlan editor. Stages are placeholders that write empty artifacts — real implementations fill in next.
