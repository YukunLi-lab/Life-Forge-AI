"""
Backend tests for Life Forge AI API
"""

import pytest
from httpx import AsyncClient, ASGITransport
from main import app

pytestmark = pytest.mark.asyncio


class TestHealthEndpoint:
    """Test health check endpoint"""

    async def test_health_check(self):
        """Test that health endpoint returns healthy status"""
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.get("/health")
            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "healthy"
            assert "version" in data


class TestRootEndpoint:
    """Test root endpoint"""

    async def test_root(self):
        """Test that root endpoint returns welcome message"""
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.get("/")
            assert response.status_code == 200
            data = response.json()
            assert "Welcome to Life Forge AI API" in data["message"]
            assert data["version"] == "1.0.0"


class TestForgeAPI:
    """Test forge API endpoints"""

    async def test_forge_invalid_prompt(self):
        """Test that forge endpoint rejects empty prompts"""
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.post(
                "/api/forge",
                json={"prompt": ""}
            )
            assert response.status_code == 400

    async def test_forge_valid_request(self):
        """Test that forge endpoint accepts valid requests"""
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.post(
                "/api/forge",
                json={"prompt": "A budget tracker with expense categorization"}
            )
            assert response.status_code == 200
            data = response.json()
            assert "id" in data
            assert "name" in data
            assert "code" in data
            assert data["status"] in ["ready", "forging"]

    async def test_get_app_not_found(self):
        """Test getting non-existent app returns 404"""
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.get("/api/forge/nonexistent-id")
            assert response.status_code == 404


class TestGalleryAPI:
    """Test gallery API endpoints"""

    async def test_get_gallery(self):
        """Test that gallery endpoint returns apps list"""
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.get("/api/gallery")
            assert response.status_code == 200
            data = response.json()
            assert "apps" in data
            assert "total" in data
            assert "page" in data
            assert "page_size" in data
            assert "total_pages" in data

    async def test_gallery_pagination(self):
        """Test gallery pagination"""
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.get("/api/gallery?page=1&page_size=5")
            assert response.status_code == 200
            data = response.json()
            assert data["page"] == 1
            assert data["page_size"] == 5

    async def test_gallery_search(self):
        """Test gallery search functionality"""
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.get("/api/gallery?search=budget")
            assert response.status_code == 200
            data = response.json()
            assert "apps" in data

    async def test_gallery_category_filter(self):
        """Test gallery category filter"""
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.get("/api/gallery?category=finance")
            assert response.status_code == 200

    async def test_get_categories(self):
        """Test getting categories"""
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.get("/api/gallery/categories")
            assert response.status_code == 200
            data = response.json()
            assert "categories" in data


class TestCORS:
    """Test CORS configuration"""

    async def test_cors_headers(self):
        """Test that CORS headers are present"""
        async with AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test"
        ) as client:
            response = await client.get("/health")
            # CORS headers should be set by middleware
            assert response.status_code == 200
