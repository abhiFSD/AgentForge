"""
Comprehensive tests for health check endpoints.

Tests:
- Main health check endpoint
- Database health check
- Readiness probe (Kubernetes)
- Liveness probe (Kubernetes)
- Service status reporting
"""
import pytest
from httpx import AsyncClient


class TestHealthCheck:
    """Test GET /health"""
    
    @pytest.mark.asyncio
    async def test_health_check_success(self, client: AsyncClient):
        """Should return healthy status with all required fields"""
        response = await client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        
        # Check required fields
        assert "status" in data
        assert data["status"] in ["healthy", "degraded"]
        assert "version" in data
        assert "timestamp" in data
        assert "environment" in data
        
        # Timestamp should be ISO format
        assert "T" in data["timestamp"]
        assert data["timestamp"].endswith("Z")
    
    @pytest.mark.asyncio
    async def test_health_check_includes_database_service(self, client: AsyncClient):
        """Should include database service status"""
        response = await client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "services" in data
        assert "database" in data["services"]
        assert "status" in data["services"]["database"]
        assert data["services"]["database"]["status"] in ["healthy", "unhealthy"]
    
    @pytest.mark.asyncio
    async def test_health_check_no_auth_required(self, client: AsyncClient):
        """Should not require authentication"""
        response = await client.get("/api/v1/health")
        assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_health_check_response_time(self, client: AsyncClient):
        """Should respond quickly (under 5 seconds)"""
        import time
        start = time.time()
        response = await client.get("/api/v1/health")
        duration = time.time() - start
        
        assert response.status_code == 200
        assert duration < 5.0, f"Health check took {duration}s, should be < 5s"
    
    @pytest.mark.asyncio
    async def test_health_check_version_present(self, client: AsyncClient):
        """Should include version information"""
        response = await client.get("/api/v1/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "version" in data
        assert isinstance(data["version"], str)
        assert len(data["version"]) > 0


class TestDatabaseHealth:
    """Test GET /api/v1/health/database"""
    
    @pytest.mark.asyncio
    async def test_database_health_success(self, client: AsyncClient):
        """Should return detailed database health info"""
        response = await client.get("/api/v1/health/database")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "status" in data
        assert "timestamp" in data
        assert "database" in data
        
        db_info = data["database"]
        assert "status" in db_info
    
    @pytest.mark.asyncio
    async def test_database_health_includes_version(self, client: AsyncClient):
        """Should include database version when connected"""
        response = await client.get("/api/v1/health/database")
        
        assert response.status_code == 200
        data = response.json()
        
        if data["database"]["status"] == "connected":
            assert "version" in data["database"]
            assert "PostgreSQL" in data["database"]["version"] or "postgres" in data["database"]["version"].lower()
    
    @pytest.mark.asyncio
    async def test_database_health_includes_migration_status(self, client: AsyncClient):
        """Should include alembic migration status"""
        response = await client.get("/api/v1/health/database")
        
        assert response.status_code == 200
        data = response.json()
        
        if data["database"]["status"] == "connected":
            assert "migration" in data["database"]
    
    @pytest.mark.asyncio
    async def test_database_health_includes_table_count(self, client: AsyncClient):
        """Should include number of tables"""
        response = await client.get("/api/v1/health/database")
        
        assert response.status_code == 200
        data = response.json()
        
        if data["database"]["status"] == "connected" and "tables" in data["database"]:
            assert isinstance(data["database"]["tables"], int)
            assert data["database"]["tables"] > 0
    
    @pytest.mark.asyncio
    async def test_database_health_no_auth_required(self, client: AsyncClient):
        """Should not require authentication"""
        response = await client.get("/api/v1/health/database")
        assert response.status_code == 200


class TestReadinessProbe:
    """Test GET /api/v1/health/ready (Kubernetes readiness probe)"""
    
    @pytest.mark.asyncio
    async def test_readiness_probe_ready(self, client: AsyncClient):
        """Should return ready=true when database is available"""
        response = await client.get("/api/v1/health/ready")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "ready" in data
        assert "timestamp" in data
        
        # Should be ready if database is up
        assert isinstance(data["ready"], bool)
    
    @pytest.mark.asyncio
    async def test_readiness_probe_includes_timestamp(self, client: AsyncClient):
        """Should include timestamp in response"""
        response = await client.get("/api/v1/health/ready")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "timestamp" in data
        assert "T" in data["timestamp"]
        assert data["timestamp"].endswith("Z")
    
    @pytest.mark.asyncio
    async def test_readiness_probe_no_auth_required(self, client: AsyncClient):
        """Should not require authentication"""
        response = await client.get("/api/v1/health/ready")
        assert response.status_code == 200


class TestLivenessProbe:
    """Test GET /api/v1/health/live (Kubernetes liveness probe)"""
    
    @pytest.mark.asyncio
    async def test_liveness_probe_alive(self, client: AsyncClient):
        """Should always return alive=true"""
        response = await client.get("/api/v1/health/live")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "alive" in data
        assert data["alive"] is True
        assert "timestamp" in data
    
    @pytest.mark.asyncio
    async def test_liveness_probe_fast_response(self, client: AsyncClient):
        """Should respond very quickly (no DB checks)"""
        import time
        start = time.time()
        response = await client.get("/api/v1/health/live")
        duration = time.time() - start
        
        assert response.status_code == 200
        assert duration < 1.0, f"Liveness probe took {duration}s, should be < 1s"
    
    @pytest.mark.asyncio
    async def test_liveness_probe_no_auth_required(self, client: AsyncClient):
        """Should not require authentication"""
        response = await client.get("/api/v1/health/live")
        assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_liveness_probe_includes_timestamp(self, client: AsyncClient):
        """Should include ISO timestamp"""
        response = await client.get("/api/v1/health/live")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "timestamp" in data
        assert "T" in data["timestamp"]
