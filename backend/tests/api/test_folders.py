"""
Tests for folder CRUD endpoints.
"""
import pytest
from httpx import AsyncClient
from uuid import uuid4

from tests.utils import assert_valid_uuid, assert_valid_datetime, assert_response_schema


class TestFolderEndpoints:
    """Test suite for folder API endpoints"""
    
    @pytest.mark.asyncio
    async def test_list_folders_in_workspace(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace, test_folder
    ):
        """Should return folders in workspace"""
        override_auth()
        
        response = await client.get(
            f"/api/v1/workspaces/{test_workspace.id}/folders",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert any(f["id"] == str(test_folder.id) for f in data)
    
    @pytest.mark.asyncio
    async def test_list_folders_filter_by_parent(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_folder, test_subfolder
    ):
        """Should filter folders by parent_id"""
        override_auth()
        
        response = await client.get(
            f"/api/v1/workspaces/{test_folder.workspace_id}/folders",
            params={"parent_id": str(test_folder.id)},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1
        assert any(f["id"] == str(test_subfolder.id) for f in data)
    
    @pytest.mark.asyncio
    async def test_create_folder_success(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace
    ):
        """Should create new folder"""
        override_auth()
        
        payload = {
            "name": "Reports",
            "parent_id": None
        }
        response = await client.post(
            f"/api/v1/workspaces/{test_workspace.id}/folders",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        
        assert_response_schema(data, ["id", "name", "workspace_id", "created_at"])
        assert data["name"] == "Reports"
        assert data["workspace_id"] == str(test_workspace.id)
        assert_valid_uuid(data["id"])
    
    @pytest.mark.asyncio
    async def test_create_subfolder(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace, test_folder
    ):
        """Should create subfolder with parent_id"""
        override_auth()
        
        payload = {
            "name": "Q1",
            "parent_id": str(test_folder.id)
        }
        response = await client.post(
            f"/api/v1/workspaces/{test_workspace.id}/folders",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        
        assert data["name"] == "Q1"
        assert data["parent_id"] == str(test_folder.id)
    
    @pytest.mark.asyncio
    async def test_create_folder_invalid_name_empty(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace
    ):
        """Should reject empty folder name"""
        override_auth()
        
        payload = {"name": ""}
        response = await client.post(
            f"/api/v1/workspaces/{test_workspace.id}/folders",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 422
    
    @pytest.mark.asyncio
    async def test_update_folder_name(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_folder
    ):
        """Should update folder name"""
        override_auth()
        
        payload = {"name": "Updated Name"}
        response = await client.patch(
            f"/api/v1/folders/{test_folder.id}",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"
    
    @pytest.mark.asyncio
    async def test_move_folder_to_new_parent(
        self, client: AsyncClient, auth_headers, override_auth, test_user, folder_tree
    ):
        """Should move folder to different parent"""
        override_auth()
        
        child1 = folder_tree["child1"]
        child2 = folder_tree["child2"]
        
        payload = {"parent_id": str(child2.id)}
        response = await client.patch(
            f"/api/v1/folders/{child1.id}",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["parent_id"] == str(child2.id)
    
    @pytest.mark.asyncio
    async def test_delete_folder_success(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_folder, mock_s3, mock_qdrant
    ):
        """Should delete folder"""
        override_auth()
        
        response = await client.delete(f"/api/v1/folders/{test_folder.id}", headers=auth_headers)
        
        assert response.status_code == 204
        
        # Verify folder is deleted
        get_response = await client.get(f"/api/v1/folders/{test_folder.id}", headers=auth_headers)
        assert get_response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_delete_folder_cascades_to_children(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_folder, test_subfolder, mock_s3, mock_qdrant
    ):
        """Should delete folder and all subfolders"""
        override_auth()
        
        response = await client.delete(f"/api/v1/folders/{test_folder.id}", headers=auth_headers)
        
        assert response.status_code == 204
        
        # Verify subfolder is also deleted
        sub_response = await client.get(f"/api/v1/folders/{test_subfolder.id}", headers=auth_headers)
        assert sub_response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_get_folder_unauthorized(
        self, client: AsyncClient, auth_headers, override_auth, test_user, other_user_workspace, db_session
    ):
        """Should return 403 when accessing other user's folder"""
        override_auth()
        
        from app.models.folder import Folder
        other_folder = Folder(
            id=uuid4(),
            workspace_id=other_user_workspace.id,
            name="Other Folder"
        )
        db_session.add(other_folder)
        db_session.commit()
        
        response = await client.get(f"/api/v1/folders/{other_folder.id}", headers=auth_headers)
        assert response.status_code == 403
