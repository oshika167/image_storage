import pytest

@pytest.mark.asyncio
async def test_get_image_with_token(client):
    response = await client.get("/images/1?token=xxx")

    assert response.status_code in [200, 403]