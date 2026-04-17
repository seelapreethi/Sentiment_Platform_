import asyncio
from contextlib import suppress

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.analytics import router as analytics_router
from api.posts import router as posts_router
from api.routes import router as system_router
from api.websocket import router as websocket_router
from database import AsyncSessionLocal, init_db
from redis_client import redis_client
from services.alerting import AlertService

app = FastAPI(title="Sentiment Platform API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_alert_task: asyncio.Task | None = None


@app.on_event("startup")
async def startup_event():
    global _alert_task
    await init_db()

    async def alert_background_task():
        while True:
            async with AsyncSessionLocal() as session:
                service = AlertService(session)
                alert = await service.check_thresholds()
                if alert:
                    await service.save_alert(alert)
            await asyncio.sleep(10)

    _alert_task = asyncio.create_task(alert_background_task())


@app.on_event("shutdown")
async def shutdown_event():
    if _alert_task:
        _alert_task.cancel()
        with suppress(asyncio.CancelledError):
            await _alert_task
    await redis_client.aclose()


app.include_router(system_router)
app.include_router(posts_router)
app.include_router(analytics_router)
app.include_router(websocket_router)
