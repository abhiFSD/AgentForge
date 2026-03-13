"""
Agent API Routes
Endpoints for agent CRUD and template management.
"""

from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db, get_current_user
from app.schemas.agent import (
    AgentCreate,
    AgentUpdate,
    AgentResponse,
    AgentTemplateResponse
)
from app.services.agent_service import AgentService
from app.models.user import User


router = APIRouter()


@router.get("", response_model=List[AgentResponse])
async def list_agents(
    workspace_id: Optional[UUID] = Query(None, description="Filter by workspace ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List user's agents
    
    Returns all agents owned by the user, optionally filtered by workspace.
    """
    service = AgentService(db)
    try:
        agents = service.list_agents(
            user_id=current_user.id,
            workspace_id=workspace_id
        )
        return agents
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list agents: {str(e)}"
        )


@router.get("/templates", response_model=List[AgentTemplateResponse])
async def list_agent_templates():
    """
    List pre-built agent templates
    
    Returns all available agent templates that users can use to create agents.
    No authentication required as templates are public.
    """
    service = AgentService(None)  # No DB needed for templates
    try:
        templates = service.get_templates()
        return templates
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list templates: {str(e)}"
        )


@router.post("", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(
    data: AgentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create a new agent
    
    Creates an agent with the specified configuration. Can create from scratch
    or from a template by providing template_id.
    """
    service = AgentService(db)
    try:
        # If template_id provided, create from template
        if data.template_id:
            agent = service.create_from_template(
                user_id=current_user.id,
                workspace_id=data.workspace_id,
                template_id=data.template_id,
                name=data.name
            )
        else:
            # Create custom agent
            agent = service.create_agent(
                user_id=current_user.id,
                data=data
            )
        return agent
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create agent: {str(e)}"
        )


@router.post("/from-template/{template_id}", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent_from_template(
    template_id: str,
    workspace_id: UUID,
    name: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create agent from template
    
    Convenience endpoint to create an agent from a pre-built template.
    """
    service = AgentService(db)
    try:
        agent = service.create_from_template(
            user_id=current_user.id,
            workspace_id=workspace_id,
            template_id=template_id,
            name=name
        )
        return agent
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create agent from template: {str(e)}"
        )


@router.get("/{agent_id}", response_model=AgentResponse)
async def get_agent(
    agent_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get agent details
    
    Returns full agent configuration including folders, tools, and integrations.
    """
    service = AgentService(db)
    try:
        agent = service.get_agent(
            agent_id=agent_id,
            user_id=current_user.id
        )
        return agent
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get agent: {str(e)}"
        )


@router.patch("/{agent_id}", response_model=AgentResponse)
async def update_agent(
    agent_id: UUID,
    data: AgentUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update agent
    
    Updates agent configuration. Only provided fields will be updated.
    """
    service = AgentService(db)
    try:
        agent = service.update_agent(
            agent_id=agent_id,
            user_id=current_user.id,
            data=data
        )
        return agent
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update agent: {str(e)}"
        )


@router.delete("/{agent_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_agent(
    agent_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete agent
    
    Permanently deletes the agent and all its associations.
    """
    service = AgentService(db)
    try:
        service.delete_agent(
            agent_id=agent_id,
            user_id=current_user.id
        )
        return None
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete agent: {str(e)}"
        )


@router.post("/{agent_id}/clone", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def clone_agent(
    agent_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Clone agent
    
    Creates a copy of the specified agent with all its configuration.
    The clone will be named "Copy of [original name]".
    """
    service = AgentService(db)
    try:
        agent = service.clone_agent(
            agent_id=agent_id,
            user_id=current_user.id
        )
        return agent
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to clone agent: {str(e)}"
        )
