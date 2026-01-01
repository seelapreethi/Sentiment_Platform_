#  Real-Time Sentiment Analysis Platform

## Project Title & Description

The Real-Time Sentiment Analysis Platform is a distributed, containerized system that ingests text data, performs sentiment and emotion analysis using NLP models, stores results in a database, and serves real-time analytics through REST APIs and WebSockets. The platform provides a live dashboard for monitoring sentiment trends and system behavior in near real time.


##  Features

* Real-time sentiment analysis (positive, negative, neutral)
* WebSocket-based live updates for dashboard metrics
* Interactive dashboard with charts and KPIs
* Distributed microservices architecture (6 services)
* PostgreSQL for persistent storage
* Redis for streaming and messaging
* Scalable ingestion and worker services
* **Recent Feed component (WebSocket-ready; backend currently emits aggregated sentiment updates)**


##  Architecture Overview

The system is built using a microservices architecture with independent services for ingestion, processing, storage, and visualization.

 See detailed architecture in **[ARCHITECTURE.md](./ARCHITECTURE.md)**


##  Prerequisites

Ensure the following are installed on your system:

* Docker **20.10+**
* Docker Compose **v2.0+**
* Minimum **4GB RAM**
* Free ports: **3000**, **8000**
* Internet access (for pulling Docker images)



##  Quick Start (Copy-Paste Executable)

# Clone repository
git clone <repo-url>
cd sentiment-platform

# Copy environment template
cp .env.example .env

# (Optional) Edit environment variables
nano .env

# Start all services
docker-compose up -d

# Wait for services to become healthy (30–60 seconds)
docker-compose ps

# Access dashboard
# Open in browser:
http://localhost:3000

# Stop services
docker-compose down

##  Configuration

All configuration is managed via environment variables.

### Backend / Worker

* `DATABASE_URL` – PostgreSQL connection string
* `REDIS_URL` – Redis connection string

### Ingestor

* `REDIS_HOST` – Redis hostname
* `REDIS_PORT` – Redis port
* `REDIS_STREAM_NAME` – Redis stream name for posts

### Alerting

* `ALERT_NEGATIVE_RATIO_THRESHOLD` – Negative/Positive ratio threshold
* `ALERT_WINDOW_MINUTES` – Sliding window size
* `ALERT_MIN_POSTS` – Minimum posts to trigger alert


##  API Documentation

### REST Endpoints

* `GET /api/posts` – Fetch analyzed posts
* `POST /api/posts` – Submit a post for sentiment analysis
* `GET /api/health` – Health check endpoint

### WebSocket

* `ws://localhost:8000/ws/sentiment`

  * Sends real-time sentiment aggregates
  * Message types:

    * `connected`
    * `sentiment_update`
    * `metrics_update`
    * `alert`


##  Testing Instructions

### Run Backend Tests


docker-compose exec backend pytest -v


### Run Tests With Coverage


docker-compose exec backend pytest --cov=backend --cov-report=term


 **Target Coverage:** ≥70%


##  Troubleshooting

### Dashboard loads but Recent Feed shows “Waiting for posts”

This is expected behavior when the backend is configured to emit **aggregated sentiment updates only**.
The feed component is WebSocket-ready and will populate automatically if post-level events are enabled.



### Port 3000 not accessible

* Ensure no other application is using port 3000
* Check container status:


docker-compose ps

### WebSocket connection issues

* Confirm backend is running:

curl http://localhost:8000/api/health

* Test WebSocket manually:

wscat -c ws://localhost:8000/ws/sentiment



##  Project Structure

sentiment-platform/
├── backend/
│   ├── api/
│   ├── services/
│   ├── tests/
│   └── main.py
├── frontend/
│   ├── src/
│   └── Dockerfile
├── ingester/
├── worker/
├── shared/
├── docker-compose.yml
├── .env.example
├── README.md
└── ARCHITECTURE.md


##  License

This project is licensed under the **MIT License**.
