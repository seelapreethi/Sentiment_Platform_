import pytest

@pytest.mark.asyncio
async def test_create_post_flow(client):  # Injecting the client fixture
    payload = {
        "content": "Amazing experience",
        "source": "test",
        "author": "tester"
    }
    
    response = await client.post("/api/posts", json=payload)
    
    assert response.status_code == 200
    data = response.json()
    assert "post_id" in data
    assert "sentiment" in data