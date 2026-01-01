import pytest
import asyncio
from httpx import AsyncClient
from main import app

@pytest.fixture(scope="session")
def event_loop():
    """Ensures a single event loop is used for the entire test session."""
    policy = asyncio.get_event_loop_policy()
    loop = policy.new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
async def client():
    """Async client fixture to be used across all tests."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac