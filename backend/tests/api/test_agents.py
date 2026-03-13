"""
Tests for agent CRUD and template endpoints.
"""
import pytest
from httpx import AsyncClient
from uuid import uuid4

from tests.utils import assert_valid_uuid, assert_response_schema


class TestAgentEndpoints:
    """Test suite for agent API endpoints"""
    
    @pytest.mark.asyncio
    async def test_list_agents(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_agent
    ):
        """Should return user's agents"""
        override_auth()
        
        response = await client.get("/api/v1/agents", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert any(a["id"] == str(test_agent.id) for a in data)
    
    @pytest.mark.asyncio
    async def test_list_agents_filter_by_workspace(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace, test_agent
    ):
        """Should filter agents by workspace"""
        override_auth()
        
        response = await client.get(
            "/api/v1/agents",
            params={"workspace_id": str(test_workspace.id)},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert all(a["workspace_id"] == str(test_workspace.id) for a in data)
    
    @pytest.mark.asyncio
    async def test_get_agent_templates(self, client: AsyncClient):
        """Should return pre-built agent templates"""
        response = await client.get("/api/v1/agents/templates")
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        
        if len(data) > 0:
            template = data[0]
            assert_response_schema(template, ["template_id", "name", "description", "avatar"])
    
    @pytest.mark.asyncio
    async def test_create_agent_basic(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace
    ):
        """Should create basic agent"""
        override_auth()
        
        payload = {
            "workspace_id": str(test_workspace.id),
            "name": "Finance Assistant",
            "avatar": "💰",
            "system_prompt": "You are a helpful finance assistant.",
            "language": "en",
            "folder_ids": [],
            "tools": [],
            "integration_ids": []
        }
        
        response = await client.post("/api/v1/agents", json=payload, headers=auth_headers)
        
        assert response.status_code == 201
        data = response.json()
        
        assert_response_schema(data, ["id", "name", "avatar", "workspace_id", "created_at"])
        assert data["name"] == "Finance Assistant"
        assert data["avatar"] == "💰"
        assert_valid_uuid(data["id"])
    
    @pytest.mark.asyncio
    async def test_create_agent_with_folders(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace, test_folder
    ):
        """Should create agent with folder access"""
        override_auth()
        
        payload = {
            "workspace_id": str(test_workspace.id),
            "name": "PDF Analyzer",
            "avatar": "📄",
            "system_prompt": "Analyze PDFs",
            "language": "en",
            "folder_ids": [str(test_folder.id)],
            "tools": [],
            "integration_ids": []
        }
        
        response = await client.post("/api/v1/agents", json=payload, headers=auth_headers)
        
        assert response.status_code == 201
        data = response.json()
        assert str(test_folder.id) in data["folder_ids"]
    
    @pytest.mark.asyncio
    async def test_create_agent_with_tools(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace
    ):
        """Should create agent with tools enabled"""
        override_auth()
        
        payload = {
            "workspace_id": str(test_workspace.id),
            "name": "Data Analyst",
            "avatar": "📊",
            "system_prompt": "Analyze data",
            "language": "en",
            "folder_ids": [],
            "tools": [
                {"tool_name": "pdf_extract", "enabled": True},
                {"tool_name": "csv_parse", "enabled": True}
            ],
            "integration_ids": []
        }
        
        response = await client.post("/api/v1/agents", json=payload, headers=auth_headers)
        
        assert response.status_code == 201
        data = response.json()
        assert len(data["tools"]) == 2
        assert any(t["tool_name"] == "pdf_extract" for t in data["tools"])
    
    @pytest.mark.asyncio
    async def test_create_agent_invalid_workspace(
        self, client: AsyncClient, auth_headers, override_auth, test_user, other_user_workspace
    ):
        """Should reject agent creation in other user's workspace"""
        override_auth()
        
        payload = {
            "workspace_id": str(other_user_workspace.id),
            "name": "Invalid Agent",
            "avatar": "❌"
        }
        
        response = await client.post("/api/v1/agents", json=payload, headers=auth_headers)
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_get_agent_details(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_agent
    ):
        """Should return agent details"""
        override_auth()
        
        response = await client.get(f"/api/v1/agents/{test_agent.id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == str(test_agent.id)
        assert data["name"] == test_agent.name
        assert "folder_ids" in data
        assert "tools" in data
    
    @pytest.mark.asyncio
    async def test_update_agent_name(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_agent
    ):
        """Should update agent name"""
        override_auth()
        
        payload = {"name": "Updated Agent Name"}
        response = await client.patch(
            f"/api/v1/agents/{test_agent.id}",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Agent Name"
    
    @pytest.mark.asyncio
    async def test_update_agent_add_folders(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_agent, test_folder
    ):
        """Should update agent folders"""
        override_auth()
        
        payload = {"folder_ids": [str(test_folder.id)]}
        response = await client.patch(
            f"/api/v1/agents/{test_agent.id}",
            json=payload,
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert str(test_folder.id) in data["folder_ids"]
    
    @pytest.mark.asyncio
    async def test_delete_agent(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_agent
    ):
        """Should delete agent"""
        override_auth()
        
        response = await client.delete(f"/api/v1/agents/{test_agent.id}", headers=auth_headers)
        
        assert response.status_code == 204
        
        # Verify agent is deleted
        get_response = await client.get(f"/api/v1/agents/{test_agent.id}", headers=auth_headers)
        assert get_response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_clone_agent(
        self, client: AsyncClient, auth_headers, override_auth, test_user, agent_with_folders
    ):
        """Should clone agent with all settings"""
        override_auth()
        
        response = await client.post(
            f"/api/v1/agents/{agent_with_folders.id}/clone",
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        
        assert data["id"] != str(agent_with_folders.id)
        assert "Copy of" in data["name"] or data["name"] == agent_with_folders.name
        assert data["system_prompt"] == agent_with_folders.system_prompt
    
    @pytest.mark.asyncio
    async def test_create_agent_from_template(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_workspace
    ):
        """Should create agent from template"""
        override_auth()
        
        # First, get templates
        templates_response = await client.get("/api/v1/agents/templates")
        templates = templates_response.json()
        
        if len(templates) > 0:
            template = templates[0]
            
            payload = {
                "workspace_id": str(test_workspace.id),
                "template_id": template["template_id"],
                "name": template["name"],
                "avatar": template["avatar"],
                "system_prompt": template.get("default_system_prompt", ""),
                "language": "en",
                "folder_ids": [],
                "tools": [],
                "integration_ids": []
            }
            
            response = await client.post("/api/v1/agents", json=payload, headers=auth_headers)
            assert response.status_code == 201
