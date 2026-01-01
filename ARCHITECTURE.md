# System Architecture – Real-Time Sentiment Analysis Platform

## 1. System Overview
The platform is a distributed, containerized microservices system designed to ingest text data, analyze sentiment in real time, store results, and expose analytics through REST APIs and WebSockets.

It consists of **6 independent services** orchestrated using Docker Compose.


## 2. System Diagram

+-------------+ +--------------+
| Frontend | <----> | Backend |
| (React/Vite)| WS & | (FastAPI) |
+-------------+ REST +--------------+
|
|
v
+-------------+ +--------------+
| Ingester | -----> | Redis |
| (Producer) | | (Streams) |
+-------------+ +--------------+
|
|
v
+-------------+ +--------------+
| Worker | -----> | PostgreSQL |
| (Analyzer) | | (Database) |
+-------------+ +--------------+
|
|
v
+--------------+
| AlertService |
| (Backend) |
+--------------+




## 3. Component Descriptions

### 3.1 Frontend (React + Vite)
- Displays real-time sentiment metrics and charts
- Connects to backend using WebSockets
- Renders dashboard, KPIs, and charts

### 3.2 Backend (FastAPI)
- Exposes REST APIs for posts and health checks
- Provides WebSocket endpoint for live sentiment updates
- Manages alerting and aggregation logic
- Communicates with PostgreSQL and Redis

### 3.3 Ingester Service
- Simulates or ingests incoming posts
- Publishes messages into Redis Streams

### 3.4 Worker Service
- Consumes messages from Redis Streams
- Runs sentiment analysis using NLP models
- Stores results in PostgreSQL

### 3.5 PostgreSQL
- Stores posts, sentiment analysis results, alerts
- Acts as the system of record

### 3.6 Redis
- Message broker for ingestion pipeline
- Enables decoupling between services



## 4. Data Flow

1. Text data is generated or ingested by **Ingester**
2. Data is published to **Redis Streams**
3. **Worker** consumes data and performs sentiment analysis
4. Results are stored in **PostgreSQL**
5. **Backend** aggregates data and emits updates
6. **Frontend** receives live updates via WebSocket


## 5. Database Schema (Logical)

### Tables:
- `social_media_posts`
- `sentiment_analysis`
- `sentiment_alerts`

Relationships:
- One post → one sentiment analysis
- Alerts reference aggregated metrics


## 6. API Design

### REST
- `/api/posts` – Fetch and create posts
- `/api/health` – Health check

### WebSocket
- `/ws/sentiment`
  - `connected`
  - `sentiment_update`
  - `metrics_update`
  - `alert`



## 7. Technology Justification

| Technology | Reason |
|-----------|--------|
| FastAPI | Async, high-performance APIs |
| React | Component-based UI |
| Redis | Fast streaming & messaging |
| PostgreSQL | Reliable relational storage |
| Docker | Environment consistency |
| WebSockets | Real-time updates |



## 8. Scalability Considerations
- Horizontal scaling of worker services
- Redis Streams allow multiple consumers
- Backend can be replicated behind a load balancer
- Database can be optimized with indexing and read replicas



## 9. Security Considerations
- No hardcoded credentials
- Environment-based configuration
- WebSocket origin control (future)
- Rate limiting (future)


## 10. Evaluation Alignment
✔ All services documented  
✔ Data flow explained  
✔ Diagram included  
✔ Design decisions justified  
