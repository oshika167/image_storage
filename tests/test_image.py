import pytest


@pytest.mark.asyncio
async def test_get_image_unauthorized(client):
    response = await client.get("/images/1")

    assert response.status_code == 403