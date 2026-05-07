import pytest


@pytest.mark.asyncio
async def test_login(client):
    response = await client.post("/login", json={
        "username": "test",
        "password": "123456"
    })

    assert response.status_code == 200
    assert "access_token" in response.json()