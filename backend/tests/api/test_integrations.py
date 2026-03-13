"""
Comprehensive tests for integration management endpoints.

Tests:
- List integrations
- Create integration (various types)
- Get integration details
- Update integration
- Delete integration
- Test integration connection
- Authorization checks
"""
import pytest
from httpx import AsyncClient
from uuid import uuid4
from app.models.user import User
from app.models.integration import Integration, IntegrationType, IntegrationStatus


class TestListIntegrations:
    """Test GET /api/v1/integrations"""
    
    @pytest.mark.asyncio
    async def test_list_integrations_empty(
        self,
        client: AsyncClient,
        test_user: User,
        override_auth
    ):
        """Should return empty list when user has no integrations"""
        override_auth()
        
        response = await client.get("/api/v1/integrations")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 0
    
    @pytest.mark.asyncio
    async def test_list_integrations_with_data(
        self,
        client: AsyncClient,
        test_user: User,
        test_integration: Integration,
        override_auth
    ):
        """Should return user's integrations"""
        override_auth()
        
        response = await client.get("/api/v1/integrations")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        
        # Check integration structure
        integration = data[0]
        assert "id" in integration
        assert "type" in integration
        assert "name" in integration
        assert "status" in integration
        assert "created_at" in integration
        
        # Config should NOT be exposed
        assert "config" not in integration or integration["config"] is None
    
    @pytest.mark.asyncio
    async def test_list_integrations_only_shows_user_integrations(
        self,
        client: AsyncClient,
        test_user: User,
        other_user: User,
        db_session,
        override_auth
    ):
        """Should only return current user's integrations"""
        # Create integration for other user
        other_integration = Integration(
            id=uuid4(),
            user_id=other_user.id,
            type=IntegrationType.GOOGLE_CALENDAR,
            name="Other User's Calendar",
            config="encrypted",
            status=IntegrationStatus.ACTIVE
        )
        db_session.add(other_integration)
        db_session.commit()
        
        override_auth()
        
        response = await client.get("/api/v1/integrations")
        
        assert response.status_code == 200
        data = response.json()
        
        # Should not include other user's integration
        integration_ids = [i["id"] for i in data]
        assert str(other_integration.id) not in integration_ids
    
    @pytest.mark.asyncio
    async def test_list_integrations_requires_auth(self, client: AsyncClient):
        """Should require authentication"""
        response = await client.get("/api/v1/integrations")
        
        assert response.status_code in [401, 403]


class TestCreateIntegration:
    """Test POST /api/v1/integrations"""
    
    @pytest.mark.asyncio
    async def test_create_google_calendar_integration(
        self,
        client: AsyncClient,
        test_user: User,
        db_session,
        override_auth
    ):
        """Should create Google Calendar integration"""
        override_auth()
        
        payload = {
            "type": "google_calendar",
            "name": "My Google Calendar",
            "config": {
                "access_token": "token123",
                "refresh_token": "refresh123",
                "calendar_id": "primary"
            }
        }
        
        response = await client.post("/api/v1/integrations", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        
        assert data["type"] == payload["type"]
        assert data["name"] == payload["name"]
        assert data["status"] == "active"
        assert "id" in data
        assert "created_at" in data
    
    @pytest.mark.asyncio
    async def test_create_database_integration(
        self,
        client: AsyncClient,
        test_user: User,
        override_auth
    ):
        """Should create database integration"""
        override_auth()
        
        payload = {
            "type": "postgres",
            "name": "Production DB",
            "config": {
                "host": "db.example.com",
                "port": 5432,
                "database": "mydb",
                "username": "user",
                "password": "pass"
            }
        }
        
        response = await client.post("/api/v1/integrations", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert data["type"] == payload["type"]
        assert data["name"] == payload["name"]
    
    @pytest.mark.asyncio
    async def test_create_api_integration(
        self,
        client: AsyncClient,
        test_user: User,
        override_auth
    ):
        """Should create API integration"""
        override_auth()
        
        payload = {
            "type": "custom_api",
            "name": "External API",
            "config": {
                "base_url": "https://api.example.com",
                "api_key": "key123",
                "headers": {"X-Custom": "value"}
            }
        }
        
        response = await client.post("/api/v1/integrations", json=payload)
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == payload["name"]
    
    @pytest.mark.asyncio
    async def test_create_integration_encrypts_config(
        self,
        client: AsyncClient,
        test_user: User,
        db_session,
        override_auth
    ):
        """Should encrypt sensitive config data"""
        override_auth()
        
        payload = {
            "type": "postgres",
            "name": "DB Connection",
            "config": {
                "host": "localhost",
                "password": "secret123"
            }
        }
        
        response = await client.post("/api/v1/integrations", json=payload)
        
        assert response.status_code == 201
        
        # Config should not be returned in response
        data = response.json()
        assert "config" not in data or data["config"] is None
    
    @pytest.mark.asyncio
    async def test_create_integration_missing_required_fields(
        self,
        client: AsyncClient,
        test_user: User,
        override_auth
    ):
        """Should reject integration without required fields"""
        override_auth()
        
        # Missing type
        response = await client.post("/api/v1/integrations", json={
            "name": "Test",
            "config": {}
        })
        assert response.status_code == 422
        
        # Missing name
        response = await client.post("/api/v1/integrations", json={
            "type": "postgres",
            "config": {}
        })
        assert response.status_code == 422
    
    @pytest.mark.asyncio
    async def test_create_integration_requires_auth(self, client: AsyncClient):
        """Should require authentication"""
        payload = {
            "type": "postgres",
            "name": "Test DB",
            "config": {}
        }
        
        response = await client.post("/api/v1/integrations", json=payload)
        
        assert response.status_code in [401, 403]


class TestGetIntegration:
    """Test GET /api/v1/integrations/{integration_id}"""
    
    @pytest.mark.asyncio
    async def test_get_integration_success(
        self,
        client: AsyncClient,
        test_user: User,
        test_integration: Integration,
        override_auth
    ):
        """Should get integration by ID"""
        override_auth()
        
        response = await client.get(f"/api/v1/integrations/{test_integration.id}")
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == str(test_integration.id)
        assert data["type"] == test_integration.type.value
        assert data["name"] == test_integration.name
        assert data["status"] == test_integration.status.value
    
    @pytest.mark.asyncio
    async def test_get_integration_not_found(
        self,
        client: AsyncClient,
        test_user: User,
        override_auth
    ):
        """Should return 404 for non-existent integration"""
        override_auth()
        
        fake_id = uuid4()
        response = await client.get(f"/api/v1/integrations/{fake_id}")
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_get_integration_unauthorized_access(
        self,
        client: AsyncClient,
        test_user: User,
        other_user: User,
        db_session,
        override_auth
    ):
        """Should deny access to other user's integration"""
        # Create integration for other user
        other_integration = Integration(
            id=uuid4(),
            user_id=other_user.id,
            type=IntegrationType.GOOGLE_CALENDAR,
            name="Other's Integration",
            config="encrypted",
            status=IntegrationStatus.ACTIVE
        )
        db_session.add(other_integration)
        db_session.commit()
        
        override_auth()
        
        response = await client.get(f"/api/v1/integrations/{other_integration.id}")
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_get_integration_requires_auth(
        self,
        client: AsyncClient,
        test_integration: Integration
    ):
        """Should require authentication"""
        response = await client.get(f"/api/v1/integrations/{test_integration.id}")
        
        assert response.status_code in [401, 403]


class TestUpdateIntegration:
    """Test PATCH /api/v1/integrations/{integration_id}"""
    
    @pytest.mark.asyncio
    async def test_update_integration_name(
        self,
        client: AsyncClient,
        test_user: User,
        test_integration: Integration,
        override_auth
    ):
        """Should update integration name"""
        override_auth()
        
        payload = {
            "name": "Updated Calendar Name"
        }
        
        response = await client.patch(
            f"/api/v1/integrations/{test_integration.id}",
            json=payload
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == payload["name"]
    
    @pytest.mark.asyncio
    async def test_update_integration_config(
        self,
        client: AsyncClient,
        test_user: User,
        test_integration: Integration,
        override_auth
    ):
        """Should update integration config"""
        override_auth()
        
        payload = {
            "config": {
                "new_setting": "value"
            }
        }
        
        response = await client.patch(
            f"/api/v1/integrations/{test_integration.id}",
            json=payload
        )
        
        assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_update_integration_not_found(
        self,
        client: AsyncClient,
        test_user: User,
        override_auth
    ):
        """Should return 404 for non-existent integration"""
        override_auth()
        
        fake_id = uuid4()
        payload = {"name": "New Name"}
        
        response = await client.patch(
            f"/api/v1/integrations/{fake_id}",
            json=payload
        )
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_update_other_user_integration(
        self,
        client: AsyncClient,
        test_user: User,
        other_user: User,
        db_session,
        override_auth
    ):
        """Should deny updating other user's integration"""
        other_integration = Integration(
            id=uuid4(),
            user_id=other_user.id,
            type=IntegrationType.POSTGRES,
            name="Other's DB",
            config="encrypted",
            status=IntegrationStatus.ACTIVE
        )
        db_session.add(other_integration)
        db_session.commit()
        
        override_auth()
        
        payload = {"name": "Hacked Name"}
        response = await client.patch(
            f"/api/v1/integrations/{other_integration.id}",
            json=payload
        )
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_update_integration_requires_auth(
        self,
        client: AsyncClient,
        test_integration: Integration
    ):
        """Should require authentication"""
        payload = {"name": "New Name"}
        
        response = await client.patch(
            f"/api/v1/integrations/{test_integration.id}",
            json=payload
        )
        
        assert response.status_code in [401, 403]


class TestDeleteIntegration:
    """Test DELETE /api/v1/integrations/{integration_id}"""
    
    @pytest.mark.asyncio
    async def test_delete_integration_success(
        self,
        client: AsyncClient,
        test_user: User,
        test_integration: Integration,
        db_session,
        override_auth
    ):
        """Should delete integration"""
        override_auth()
        
        response = await client.delete(f"/api/v1/integrations/{test_integration.id}")
        
        assert response.status_code == 204
        
        # Verify integration deleted
        from app.models.integration import Integration as IntegrationModel
        deleted = db_session.query(IntegrationModel).filter(
            IntegrationModel.id == test_integration.id
        ).first()
        assert deleted is None
    
    @pytest.mark.asyncio
    async def test_delete_integration_not_found(
        self,
        client: AsyncClient,
        test_user: User,
        override_auth
    ):
        """Should return 404 for non-existent integration"""
        override_auth()
        
        fake_id = uuid4()
        response = await client.delete(f"/api/v1/integrations/{fake_id}")
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_delete_other_user_integration(
        self,
        client: AsyncClient,
        test_user: User,
        other_user: User,
        db_session,
        override_auth
    ):
        """Should deny deleting other user's integration"""
        other_integration = Integration(
            id=uuid4(),
            user_id=other_user.id,
            type=IntegrationType.GOOGLE_DRIVE,
            name="Other's Drive",
            config="encrypted",
            status=IntegrationStatus.ACTIVE
        )
        db_session.add(other_integration)
        db_session.commit()
        
        override_auth()
        
        response = await client.delete(f"/api/v1/integrations/{other_integration.id}")
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_delete_integration_requires_auth(
        self,
        client: AsyncClient,
        test_integration: Integration
    ):
        """Should require authentication"""
        response = await client.delete(f"/api/v1/integrations/{test_integration.id}")
        
        assert response.status_code in [401, 403]


class TestTestIntegration:
    """Test POST /api/v1/integrations/{integration_id}/test"""
    
    @pytest.mark.asyncio
    async def test_test_integration_success(
        self,
        client: AsyncClient,
        test_user: User,
        test_integration: Integration,
        override_auth
    ):
        """Should test integration connection"""
        override_auth()
        
        response = await client.post(
            f"/api/v1/integrations/{test_integration.id}/test"
        )
        
        assert response.status_code == 200
        data = response.json()
        
        assert "success" in data
        assert "message" in data
    
    @pytest.mark.asyncio
    async def test_test_integration_not_found(
        self,
        client: AsyncClient,
        test_user: User,
        override_auth
    ):
        """Should return 404 for non-existent integration"""
        override_auth()
        
        fake_id = uuid4()
        response = await client.post(f"/api/v1/integrations/{fake_id}/test")
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_test_integration_unauthorized(
        self,
        client: AsyncClient,
        test_user: User,
        other_user: User,
        db_session,
        override_auth
    ):
        """Should deny testing other user's integration"""
        other_integration = Integration(
            id=uuid4(),
            user_id=other_user.id,
            type=IntegrationType.POSTGRES,
            name="Other's DB",
            config="encrypted",
            status=IntegrationStatus.ACTIVE
        )
        db_session.add(other_integration)
        db_session.commit()
        
        override_auth()
        
        response = await client.post(f"/api/v1/integrations/{other_integration.id}/test")
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_test_integration_requires_auth(
        self,
        client: AsyncClient,
        test_integration: Integration
    ):
        """Should require authentication"""
        response = await client.post(f"/api/v1/integrations/{test_integration.id}/test")
        
        assert response.status_code in [401, 403]
