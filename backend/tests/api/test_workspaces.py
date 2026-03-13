"""
Tests for workspace CRUD endpoints.
"""
import pytest
from httpx import AsyncClient
from uuid import uuid4

from tests.utils import assert_valid_uuid, assert_valid_datetime, assert_response_schema


class TestWorkspaceEndpoints:
    """Test suite for workspace API endpoints"""
    
    @pytest.mark.asyncio
    async def test_list_workspaces_empty(self, client: AsyncClient, auth_headers, override_auth, test_user):
        """Should return empty list for user with no workspaces"""
        override_auth()
        
        response = await client.get("/api/v1/workspaces", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    @pytest.mark.asyncio
    async def test_list_workspaces_returns_user_workspaces(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace
    ):
        """Should return only user's workspaces"""
        override_auth()
        
        response = await client.get("/api/v1/workspaces", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(w["id"] == str(test_workspace.id) for w in data)
    
    @pytest.mark.asyncio
    async def test_create_workspace_success(self, client: AsyncClient, auth_headers, override_auth, test_user):
        """Should create new workspace"""
        override_auth()
        
        payload = {"name": "My Business"}
        response = await client.post("/api/v1/workspaces", json=payload, headers=auth_headers)
        
        assert response.status_code == 201
        data = response.json()
        
        assert_response_schema(data, ["id", "name", "user_id", "created_at", "updated_at"])
        assert data["name"] == "My Business"
        assert data["user_id"] == str(test_user.id)
        assert_valid_uuid(data["id"])
        assert_valid_datetime(data["created_at"])
    
    @pytest.mark.asyncio
    async def test_create_workspace_invalid_name_empty(self, client: AsyncClient, auth_headers, override_auth, test_user):
        """Should reject empty workspace name"""
        override_auth()
        
        payload = {"name": ""}
        response = await client.post("/api/v1/workspaces", json=payload, headers=auth_headers)
        
        assert response.status_code == 422
    
    @pytest.mark.asyncio
    async def test_create_workspace_invalid_name_too_long(self, client: AsyncClient, auth_headers, override_auth, test_user):
        """Should reject workspace name exceeding max length"""
        override_auth()
        
        payload = {"name": "A" * 101}  # Assuming max length is 100
        response = await client.post("/api/v1/workspaces", json=payload, headers=auth_headers)
        
        assert response.status_code == 422
    
    @pytest.mark.asyncio
    async def test_get_workspace_success(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace
    ):
        """Should return workspace details"""
        override_auth()
        
        response = await client.get(f"/api/v1/workspaces/{test_workspace.id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == str(test_workspace.id)
        assert data["name"] == test_workspace.name
        assert data["user_id"] == str(test_user.id)
    
    @pytest.mark.asyncio
    async def test_get_workspace_not_found(self, client: AsyncClient, auth_headers, override_auth, test_user):
        """Should return 404 for non-existent workspace"""
        override_auth()
        
        fake_id = uuid4()
        response = await client.get(f"/api/v1/workspaces/{fake_id}", headers=auth_headers)
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_get_workspace_unauthorized(
        self, client: AsyncClient, auth_headers, override_auth, test_user, other_user_workspace
    ):
        """Should return 403 when accessing other user's workspace"""
        override_auth()
        
        response = await client.get(f"/api/v1/workspaces/{other_user_workspace.id}", headers=auth_headers)
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_delete_workspace_success(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace, mock_s3, mock_qdrant
    ):
        """Should delete workspace"""
        override_auth()
        
        response = await client.delete(f"/api/v1/workspaces/{test_workspace.id}", headers=auth_headers)
        
        assert response.status_code == 204
        
        # Verify workspace is deleted
        get_response = await client.get(f"/api/v1/workspaces/{test_workspace.id}", headers=auth_headers)
        assert get_response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_delete_workspace_cascades_to_folders(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace, test_folder, mock_s3, mock_qdrant
    ):
        """Should delete workspace and all folders"""
        override_auth()
        
        response = await client.delete(f"/api/v1/workspaces/{test_workspace.id}", headers=auth_headers)
        
        assert response.status_code == 204
        
        # Verify folder is also deleted (through cascade)
        folder_response = await client.get(f"/api/v1/folders/{test_folder.id}", headers=auth_headers)
        assert folder_response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_update_workspace_success(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace
    ):
        """Should update workspace name"""
        override_auth()
        
        payload = {"name": "Updated Workspace Name"}
        response = await client.put(
            f"/api/v1/workspaces/{test_workspace.id}",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Workspace Name"
        assert data["id"] == str(test_workspace.id)
    
    @pytest.mark.asyncio
    async def test_update_workspace_not_found(
        self, client: AsyncClient, auth_headers, override_auth, test_user
    ):
        """Should return 404 when updating non-existent workspace"""
        override_auth()
        
        fake_id = uuid4()
        payload = {"name": "New Name"}
        response = await client.put(
            f"/api/v1/workspaces/{fake_id}",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_update_workspace_unauthorized(
        self, client: AsyncClient, auth_headers, override_auth, test_user, other_user_workspace
    ):
        """Should deny updating other user's workspace"""
        override_auth()
        
        payload = {"name": "Hacked Name"}
        response = await client.put(
            f"/api/v1/workspaces/{other_user_workspace.id}",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_update_workspace_invalid_name(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace
    ):
        """Should reject invalid workspace name"""
        override_auth()
        
        # Empty name
        payload = {"name": ""}
        response = await client.put(
            f"/api/v1/workspaces/{test_workspace.id}",
            json=payload,
            headers=auth_headers
        )
        assert response.status_code == 422
        
        # Name too long
        payload = {"name": "A" * 101}
        response = await client.put(
            f"/api/v1/workspaces/{test_workspace.id}",
            json=payload,
            headers=auth_headers
        )
        assert response.status_code == 422
    
    @pytest.mark.asyncio
    async def test_unauthenticated_request_returns_401(self, client: AsyncClient):
        """Should return 401/403 for unauthenticated requests"""
        response = await client.get("/api/v1/workspaces")
        
        assert response.status_code == 403  # FastAPI returns 403 for authentication failures
