# Real-Time Sentiment Analysis Platform

A distributed full-stack app that ingests live text events, runs sentiment analysis, stores analytics, and streams real-time dashboard updates over WebSockets.

## Highlights

- **Modern UI dashboard** with live metrics, trend chart, pie distribution, and feed.
- **Realtime streaming** via FastAPI WebSocket endpoint.
- **Microservice architecture**: backend API, worker, ingester, Redis, PostgreSQL, frontend.
- **Deploy-ready Docker Compose** workflow.
- **Manual post publisher** built into UI for demos and QA.

---

## Architecture

```
Ingester -> Redis Stream -> Worker -> PostgreSQL <- Backend API + WS <- Frontend
```

- `ingester/`: synthetic social stream generator.
- `worker/`: consumes stream and writes sentiment analysis.
- `backend/`: APIs, analytics, alerts, WebSocket updates.
- `frontend/`: production-style React dashboard.

---

## Quick Start (Local Docker)

```bash
cp .env.example .env
docker compose up --build
```

Services:

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Health: http://localhost:8000/api/health
- WebSocket: ws://localhost:8000/ws/sentiment

Stop:

```bash
docker compose down
```

---

## API Endpoints

### Core

- `GET /api/health` – service & dependency health
- `GET /api/posts` – list posts (+ sentiment metadata)
- `POST /api/posts` – create and analyze a post

### Analytics

- `GET /api/sentiment/distribution?hours=24&source=twitter`
- `GET /api/sentiment/aggregate?period=hour&source=reddit`

### WebSocket

- `ws://localhost:8000/ws/sentiment`
  - event `connected`
  - event `sentiment_update`
  - event `post`

---

## Deployment Guide

### Option A: Single VM (Docker Compose)

1. Provision VM (2 vCPU+ recommended).
2. Install Docker + Docker Compose plugin.
3. Copy project and `.env`.
4. Set public URLs for frontend/backend via reverse proxy.
5. Run:

```bash
docker compose up --build -d
```

### Option B: Split Services (Cloud)

- Deploy backend/worker/ingester as container services.
- Use managed PostgreSQL + Redis.
- Deploy frontend as static build (Vite) behind CDN.
- Set env vars:
  - `DATABASE_URL`
  - `REDIS_URL`
  - `VITE_API_URL`
  - `VITE_WS_URL`

---

## Development Commands

Backend tests:

```bash
cd backend
pytest -q
```

Frontend build:

```bash
cd frontend
npm install
npm run build
```

---

## Resume-worthy Demo Flow

1. Open dashboard.
2. Submit a few contrasting posts from the "Publish Test Post" panel.
3. Show live updates in KPI cards, trend chart, and recent feed.
4. Explain microservice data path and alerting logic.

