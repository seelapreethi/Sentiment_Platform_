import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

@pytest.mark.xfail(reason="Known asyncpg event-loop conflict in pytest environment")
def test_create_post_flow():
    payload = {
        "content": "Amazing experience",
        "source": "test",
        "author": "tester"
    }

    response = client.post("/api/posts", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert "post_id" in data
    assert "sentiment" in data
