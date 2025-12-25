import pytest
from httpx import AsyncClient
from src.api.main import app

@pytest.mark.asyncio
async def test_full_ingestion_cycle():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        # Test Health
        health = await ac.get("/health")
        assert health.status_code == 200
        
        # Test Ingestion
        files = {'file': ('resume.txt', b'John Doe, Email: john@doe.com', 'text/plain')}
        response = await ac.post("/v1/candidates/ingest", files=files)
        
        assert response.status_code == 200
        assert "id" in response.json()