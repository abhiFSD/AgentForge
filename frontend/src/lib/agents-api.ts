/**
 * Agent Management API Client
 * Handles all agent and template operations
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface Agent {
  id: string;
  name: string;
  avatar: string;
  description?: string;
  system_prompt: string;
  language: 'en' | 'hi' | 'auto';
  color?: string;
  workspace_id: string;
  template_id?: string;
  is_template: boolean;
  is_public: boolean;
  message_count: number;
  last_used?: string;
  created_at: string;
  updated_at: string;
  folders: string[];
  tools: string[];
  integrations: string[];
}

export interface AgentTemplate {
  id: string;
  name: string;
  avatar: string;
  description: string;
  category: string;
  system_prompt: string;
  language: string;
  tools: string[];
  is_pro: boolean;
  use_count: number;
}

export interface AgentStats {
  total_messages: number;
  total_chats: number;
  avg_response_time: number;
  last_used: string;
  top_tools?: Array<{ name: string; count: number }>;
}

export interface CreateAgentData {
  name: string;
  avatar: string;
  description?: string;
  system_prompt: string;
  language?: 'en' | 'hi' | 'auto';
  color?: string;
  folder_ids?: string[];
  tool_ids?: string[];
  integration_ids?: string[];
}

export const agentsApi = {
  // List user's agents
  async listAgents(workspaceId: string): Promise<Agent[]> {
    const response = await fetch(
      `${API_BASE}/api/workspaces/${workspaceId}/agents`,
      {
        headers: {
          'Authorization': `Bearer ${getAuthToken()}`,
        },
      }
    );
    if (!response.ok) throw new Error('Failed to fetch agents');
    return response.json();
  },

  // Get agent details
  async getAgent(agentId: string): Promise<Agent> {
    const response = await fetch(`${API_BASE}/api/agents/${agentId}`, {
      headers: {
        'Authorization': `Bearer ${getAuthToken()}`,
      },
    });
    if (!response.ok) throw new Error('Failed to fetch agent');
    return response.json();
  },

  // Create agent
  async createAgent(workspaceId: string, data: CreateAgentData): Promise<Agent> {
    const response = await fetch(`${API_BASE}/api/workspaces/${workspaceId}/agents`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${getAuthToken()}`,
      },
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error('Failed to create agent');
    return response.json();
  },

  // Update agent
  async updateAgent(agentId: string, data: Partial<CreateAgentData>): Promise<Agent> {
    const response = await fetch(`${API_BASE}/api/agents/${agentId}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${getAuthToken()}`,
      },
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error('Failed to update agent');
    return response.json();
  },

  // Delete agent
  async deleteAgent(agentId: string): Promise<void> {
    const response = await fetch(`${API_BASE}/api/agents/${agentId}`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${getAuthToken()}`,
      },
    });
    if (!response.ok) throw new Error('Failed to delete agent');
  },

  // Get agent stats
  async getAgentStats(agentId: string): Promise<AgentStats> {
    const response = await fetch(`${API_BASE}/api/agents/${agentId}/stats`, {
      headers: {
        'Authorization': `Bearer ${getAuthToken()}`,
      },
    });
    if (!response.ok) throw new Error('Failed to fetch agent stats');
    return response.json();
  },

  // Templates

  // List all templates
  async listTemplates(category?: string): Promise<AgentTemplate[]> {
    const params = category ? `?category=${category}` : '';
    const response = await fetch(`${API_BASE}/api/agents/templates${params}`, {
      headers: {
        'Authorization': `Bearer ${getAuthToken()}`,
      },
    });
    if (!response.ok) throw new Error('Failed to fetch templates');
    return response.json();
  },

  // Get template details
  async getTemplate(templateId: string): Promise<AgentTemplate> {
    const response = await fetch(`${API_BASE}/api/agents/templates/${templateId}`, {
      headers: {
        'Authorization': `Bearer ${getAuthToken()}`,
      },
    });
    if (!response.ok) throw new Error('Failed to fetch template');
    return response.json();
  },

  // Create agent from template
  async createFromTemplate(
    workspaceId: string,
    templateId: string,
    customName?: string
  ): Promise<Agent> {
    const response = await fetch(
      `${API_BASE}/api/workspaces/${workspaceId}/agents/from-template/${templateId}`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${getAuthToken()}`,
        },
        body: JSON.stringify({ name: customName }),
      }
    );
    if (!response.ok) throw new Error('Failed to create agent from template');
    return response.json();
  },

  // Update agent folders
  async updateAgentFolders(agentId: string, folderIds: string[]): Promise<void> {
    const response = await fetch(`${API_BASE}/api/agents/${agentId}/folders`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${getAuthToken()}`,
      },
      body: JSON.stringify({ folder_ids: folderIds }),
    });
    if (!response.ok) throw new Error('Failed to update agent folders');
  },

  // Update agent tools
  async updateAgentTools(agentId: string, toolIds: string[]): Promise<void> {
    const response = await fetch(`${API_BASE}/api/agents/${agentId}/tools`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${getAuthToken()}`,
      },
      body: JSON.stringify({ tool_ids: toolIds }),
    });
    if (!response.ok) throw new Error('Failed to update agent tools');
  },

  // Clone agent
  async cloneAgent(agentId: string, newName: string): Promise<Agent> {
    const response = await fetch(`${API_BASE}/api/agents/${agentId}/clone`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${getAuthToken()}`,
      },
      body: JSON.stringify({ name: newName }),
    });
    if (!response.ok) throw new Error('Failed to clone agent');
    return response.json();
  },
};

// Helper to get auth token
function getAuthToken(): string {
  return typeof window !== 'undefined' 
    ? localStorage.getItem('auth_token') || ''
    : '';
}
