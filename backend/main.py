import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import init_db, AsyncSessionLocal
from api.posts import router as posts_router
from api.analytics import router as analytics_router
from api.websocket import router as websocket_router
from services.alerting import AlertService

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    await init_db()

    async def alert_background_task():
        while True:
            async with AsyncSessionLocal() as session:
                service = AlertService(session)
                await service.check_thresholds()
            await asyncio.sleep(10)

    asyncio.create_task(alert_background_task())
    print("🚨 Alert monitoring started")

# -------------------------
# HEALTH CHECK
# -------------------------
@app.get("/api/health")
async def health():
    return {"status": "ok"}

# -------------------------
# ROUTER REGISTRATION
# -------------------------
print("📦 Registering routers...")
app.include_router(posts_router)
print("✅ posts router loaded")

app.include_router(analytics_router)
print("✅ analytics router loaded")

app.include_router(websocket_router)
print("✅ websocket router loaded")
