"""
Kelola.AI — Health Endpoint Tests
====================================
Test untuk system endpoints: root (/) dan health (/health).

📚 PENJELASAN:
- Ini test paling dasar — kalau ini gagal, artinya app bahkan tidak bisa start
- test_root: verifikasi app name dan version muncul
- test_health: verifikasi database connection status

🏃 CARA RUN:
    pytest tests/test_health.py -v
"""

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.integration
class TestHealthEndpoints:
    """Test system/health endpoints."""

    @pytest.fixture
    async def client(self):
        """Simple client tanpa DB override — test real endpoints."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as c:
            yield c

    async def test_root_returns_app_info(self, client):
        """
        GET / harus return info aplikasi.
        
        📚 KENAPA INI PENTING:
        - Endpoint root adalah "smoke test" paling dasar
        - Kalau ini gagal = FastAPI app bahkan tidak bisa start
        - Load balancer biasanya check endpoint ini
        """
        response = await client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert data["app"] == "Kelola.AI"
        assert "version" in data
        assert data["status"] == "running"

    async def test_health_returns_status(self, client):
        """
        GET /health harus return status "ok".
        
        📚 KENAPA INI PENTING:
        - Health check dipakai oleh Docker, Railway, dan monitoring tools
        - Response harus selalu include database status
        - Jika DB down, health check harus tetap return (bukan crash)
        """
        response = await client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "database" in data
        assert "version" in data
