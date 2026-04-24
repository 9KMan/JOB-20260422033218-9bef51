import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.get("/health/")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


@pytest.mark.asyncio
async def test_create_ticket():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/tickets/", json={"subject": "Test", "description": "Test description"})
        assert response.status_code == 200
        data = response.json()
        assert data["subject"] == "Test"
        assert data["description"] == "Test description"


@pytest.mark.asyncio
async def test_get_ticket():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        create_resp = await client.post("/tickets/", json={"subject": "Get Test", "description": "Get test"})
        ticket_id = create_resp.json()["id"]
        response = await client.get(f"/tickets/{ticket_id}")
        assert response.status_code == 200
        assert response.json()["subject"] == "Get Test"