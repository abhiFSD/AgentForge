"""
Agent Service
Business logic for agent management, creation, and configuration.
"""

from typing import List, Optional, Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.agent import Agent, AgentFolder, AgentTool, AgentIntegration
from app.models.workspace import Workspace
from app.models.folder import Folder
from app.models.integration import Integration
from app.schemas.agent import AgentCreate, AgentUpdate, AgentResponse, ToolConfig
from app.data.agent_templates import get_all_templates, get_template_by_id


class AgentService:
    """Service for agent operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def list_agents(
        self,
        user_id: UUID,
        workspace_id: Optional[UUID] = None
    ) -> List[AgentResponse]:
        """
        List user's agents, optionally filtered by workspace
        
        Args:
            user_id: User ID
            workspace_id: Optional workspace filter
        
        Returns:
            List of agent responses
        """
        query = self.db.query(Agent).join(Workspace).filter(
            Workspace.user_id == user_id
        )
        
        if workspace_id:
            query = query.filter(Agent.workspace_id == workspace_id)
        
        agents = query.all()
        return [self._agent_to_response(agent) for agent in agents]
    
    def get_agent(self, agent_id: UUID, user_id: UUID) -> AgentResponse:
        """
        Get agent by ID with ownership verification
        
        Args:
            agent_id: Agent ID
            user_id: User ID for ownership check
        
        Returns:
            Agent response
        
        Raises:
            ValueError: If agent not found or user doesn't own it
        """
        agent = self.db.query(Agent).join(Workspace).filter(
            Agent.id == agent_id,
            Workspace.user_id == user_id
        ).first()
        
        if not agent:
            raise ValueError("Agent not found or access denied")
        
        return self._agent_to_response(agent)
    
    def get_agent_with_tools(self, agent_id: UUID, user_id: UUID) -> Agent:
        """
        Get agent model with tools loaded (for internal use)
        
        Args:
            agent_id: Agent ID
            user_id: User ID for ownership check
        
        Returns:
            Agent model with relationships loaded
        """
        agent = self.db.query(Agent).join(Workspace).filter(
            Agent.id == agent_id,
            Workspace.user_id == user_id
        ).first()
        
        if not agent:
            raise ValueError("Agent not found or access denied")
        
        return agent
    
    def create_agent(self, user_id: UUID, data: AgentCreate) -> AgentResponse:
        """
        Create new agent
        
        Args:
            user_id: User ID
            data: Agent creation data
        
        Returns:
            Created agent response
        
        Raises:
            ValueError: If workspace doesn't exist or validation fails
        """
        # Verify workspace ownership
        workspace = self.db.query(Workspace).filter(
            Workspace.id == data.workspace_id,
            Workspace.user_id == user_id
        ).first()
        
        if not workspace:
            raise ValueError("Workspace not found or access denied")
        
        # Verify folder ownership if folder_ids provided
        if data.folder_ids:
            folders = self.db.query(Folder).filter(
                Folder.id.in_(data.folder_ids),
                Folder.workspace_id == data.workspace_id
            ).all()
            
            if len(folders) != len(data.folder_ids):
                raise ValueError("Some folders not found or not in workspace")
        
        # Verify integration ownership if integration_ids provided
        if data.integration_ids:
            integrations = self.db.query(Integration).filter(
                Integration.id.in_(data.integration_ids),
                Integration.user_id == user_id
            ).all()
            
            if len(integrations) != len(data.integration_ids):
                raise ValueError("Some integrations not found or access denied")
        
        # Create agent
        agent = Agent(
            workspace_id=data.workspace_id,
            name=data.name,
            avatar=data.avatar,
            system_prompt=data.system_prompt,
            language=data.language,
            is_public=data.is_public,
            template_id=data.template_id
        )
        
        self.db.add(agent)
        self.db.flush()  # Get agent ID
        
        # Create folder associations
        for folder_id in data.folder_ids:
            agent_folder = AgentFolder(
                agent_id=agent.id,
                folder_id=folder_id
            )
            self.db.add(agent_folder)
        
        # Create tool associations
        for tool in data.tools:
            agent_tool = AgentTool(
                agent_id=agent.id,
                tool_name=tool.tool_name,
                enabled=tool.enabled,
                config=str(tool.config) if tool.config else None
            )
            self.db.add(agent_tool)
        
        # Create integration associations
        for integration_id in data.integration_ids:
            agent_integration = AgentIntegration(
                agent_id=agent.id,
                integration_id=integration_id,
                permissions="{}"  # Default empty permissions
            )
            self.db.add(agent_integration)
        
        self.db.commit()
        self.db.refresh(agent)
        
        return self._agent_to_response(agent)
    
    def create_from_template(
        self,
        user_id: UUID,
        workspace_id: UUID,
        template_id: str,
        name: Optional[str] = None
    ) -> AgentResponse:
        """
        Create agent from pre-built template
        
        Args:
            user_id: User ID
            workspace_id: Workspace ID
            template_id: Template ID
            name: Optional custom name (uses template name if not provided)
        
        Returns:
            Created agent response
        
        Raises:
            ValueError: If template not found or workspace invalid
        """
        # Get template
        template = get_template_by_id(template_id)
        if not template:
            raise ValueError(f"Template '{template_id}' not found")
        
        # Verify workspace ownership
        workspace = self.db.query(Workspace).filter(
            Workspace.id == workspace_id,
            Workspace.user_id == user_id
        ).first()
        
        if not workspace:
            raise ValueError("Workspace not found or access denied")
        
        # Create agent from template
        agent_data = AgentCreate(
            workspace_id=workspace_id,
            name=name or template["name"],
            avatar=template["avatar"],
            system_prompt=template["default_system_prompt"],
            language=template.get("default_language", "en"),
            is_public=False,
            template_id=template_id,
            folder_ids=[],  # User can add folders later
            tools=[
                ToolConfig(tool_name=tool_name, enabled=True)
                for tool_name in template["default_tools"]
            ],
            integration_ids=[]
        )
        
        return self.create_agent(user_id, agent_data)
    
    def update_agent(
        self,
        agent_id: UUID,
        user_id: UUID,
        data: AgentUpdate
    ) -> AgentResponse:
        """
        Update agent
        
        Args:
            agent_id: Agent ID
            user_id: User ID for ownership check
            data: Update data
        
        Returns:
            Updated agent response
        
        Raises:
            ValueError: If agent not found or validation fails
        """
        # Get agent
        agent = self.db.query(Agent).join(Workspace).filter(
            Agent.id == agent_id,
            Workspace.user_id == user_id
        ).first()
        
        if not agent:
            raise ValueError("Agent not found or access denied")
        
        # Update basic fields
        if data.name is not None:
            agent.name = data.name
        if data.avatar is not None:
            agent.avatar = data.avatar
        if data.system_prompt is not None:
            agent.system_prompt = data.system_prompt
        if data.language is not None:
            agent.language = data.language
        if data.is_public is not None:
            agent.is_public = data.is_public
        
        # Update folder associations if provided
        if data.folder_ids is not None:
            # Verify folders belong to workspace
            if data.folder_ids:
                folders = self.db.query(Folder).filter(
                    Folder.id.in_(data.folder_ids),
                    Folder.workspace_id == agent.workspace_id
                ).all()
                
                if len(folders) != len(data.folder_ids):
                    raise ValueError("Some folders not found or not in workspace")
            
            # Remove existing associations
            self.db.query(AgentFolder).filter(
                AgentFolder.agent_id == agent_id
            ).delete()
            
            # Create new associations
            for folder_id in data.folder_ids:
                agent_folder = AgentFolder(
                    agent_id=agent_id,
                    folder_id=folder_id
                )
                self.db.add(agent_folder)
        
        # Update tool associations if provided
        if data.tools is not None:
            # Remove existing associations
            self.db.query(AgentTool).filter(
                AgentTool.agent_id == agent_id
            ).delete()
            
            # Create new associations
            for tool in data.tools:
                agent_tool = AgentTool(
                    agent_id=agent_id,
                    tool_name=tool.tool_name,
                    enabled=tool.enabled,
                    config=str(tool.config) if tool.config else None
                )
                self.db.add(agent_tool)
        
        # Update integration associations if provided
        if data.integration_ids is not None:
            # Verify integrations belong to user
            if data.integration_ids:
                integrations = self.db.query(Integration).filter(
                    Integration.id.in_(data.integration_ids),
                    Integration.user_id == user_id
                ).all()
                
                if len(integrations) != len(data.integration_ids):
                    raise ValueError("Some integrations not found or access denied")
            
            # Remove existing associations
            self.db.query(AgentIntegration).filter(
                AgentIntegration.agent_id == agent_id
            ).delete()
            
            # Create new associations
            for integration_id in data.integration_ids:
                agent_integration = AgentIntegration(
                    agent_id=agent_id,
                    integration_id=integration_id,
                    permissions="{}"
                )
                self.db.add(agent_integration)
        
        self.db.commit()
        self.db.refresh(agent)
        
        return self._agent_to_response(agent)
    
    def delete_agent(self, agent_id: UUID, user_id: UUID) -> None:
        """
        Delete agent
        
        Args:
            agent_id: Agent ID
            user_id: User ID for ownership check
        
        Raises:
            ValueError: If agent not found
        """
        agent = self.db.query(Agent).join(Workspace).filter(
            Agent.id == agent_id,
            Workspace.user_id == user_id
        ).first()
        
        if not agent:
            raise ValueError("Agent not found or access denied")
        
        self.db.delete(agent)
        self.db.commit()
    
    def clone_agent(self, agent_id: UUID, user_id: UUID) -> AgentResponse:
        """
        Clone existing agent
        
        Args:
            agent_id: Agent ID to clone
            user_id: User ID for ownership check
        
        Returns:
            Cloned agent response
        
        Raises:
            ValueError: If agent not found
        """
        # Get original agent
        original = self.db.query(Agent).join(Workspace).filter(
            Agent.id == agent_id,
            Workspace.user_id == user_id
        ).first()
        
        if not original:
            raise ValueError("Agent not found or access denied")
        
        # Get folder and tool associations
        folder_ids = [af.folder_id for af in original.folders]
        tools = [
            ToolConfig(
                tool_name=at.tool_name,
                enabled=at.enabled,
                config=eval(at.config) if at.config else None
            )
            for at in original.tools
        ]
        integration_ids = [ai.integration_id for ai in original.integrations]
        
        # Create clone
        clone_data = AgentCreate(
            workspace_id=original.workspace_id,
            name=f"Copy of {original.name}",
            avatar=original.avatar,
            system_prompt=original.system_prompt,
            language=original.language,
            is_public=False,  # Clones are always private
            template_id=original.template_id,
            folder_ids=folder_ids,
            tools=tools,
            integration_ids=integration_ids
        )
        
        return self.create_agent(user_id, clone_data)
    
    def get_templates(self) -> List[Dict[str, Any]]:
        """
        Get all pre-built agent templates
        
        Returns:
            List of template definitions
        """
        return get_all_templates()
    
    def _agent_to_response(self, agent: Agent) -> AgentResponse:
        """Convert agent model to response schema"""
        # Get folder IDs
        folder_ids = [af.folder_id for af in agent.folders]
        
        # Get tools
        tools = [
            ToolConfig(
                tool_name=at.tool_name,
                enabled=at.enabled,
                config=eval(at.config) if at.config else None
            )
            for at in agent.tools
        ]
        
        # Get integration IDs
        integration_ids = [ai.integration_id for ai in agent.integrations]
        
        return AgentResponse(
            id=agent.id,
            workspace_id=agent.workspace_id,
            name=agent.name,
            avatar=agent.avatar,
            system_prompt=agent.system_prompt,
            language=agent.language,
            is_public=agent.is_public,
            template_id=agent.template_id,
            created_at=agent.created_at,
            updated_at=agent.updated_at,
            folder_ids=folder_ids,
            tools=tools,
            integration_ids=integration_ids
        )
