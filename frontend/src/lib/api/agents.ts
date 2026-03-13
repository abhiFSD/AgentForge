/**
 * Agent API
 * All agent-related endpoints
 */

import apiClient from './client';

export interface Agent {
  id: string;
  name: string;
  avatar: string;
  system_prompt: string;
  language: string;
  workspace_id: string;
  folder_ids: string[];
  tool_ids: string[];
  integration_ids: string[];
  is_template: boolean;
  is_public: boolean;
  message_count: number;
  created_at: string;
  updated_at: string;
  last_used_at: string | null;
}

export interface AgentTemplate {
  id: string;
  name: string;
  avatar: string;
  description: string;
  category: string;
  system_prompt: string;
  language: string;
  tool_ids: string[];
  is_pro: boolean;
}

export interface AgentCreate {
  name: string;
  avatar?: string;
  system_prompt: string;
  language: string;
  workspace_id: string;
  folder_ids?: string[];
  tool_ids?: string[];
  integration_ids?: string[];
}

export interface AgentUpdate {
  name?: string;
  avatar?: string;
  system_prompt?: string;
  language?: string;
  folder_ids?: string[];
  tool_ids?: string[];
  integration_ids?: string[];
}

export interface AgentStats {
  total_messages: number;
  total_chats: number;
  avg_response_time: number;
  last_used: string | null;
  top_tools?: Array<{ name: string; count: number }>;
}

export const agentApi = {
  /**
   * List user's agents
   */
  list: async (workspaceId: string): Promise<Agent[]> => {
    const response = await apiClient.get('/api/v1/agents', {
      params: { workspace_id: workspaceId },
    });
    return response.data;
  },

  /**
   * Get agent by ID
   */
  get: async (id: string): Promise<Agent> => {
    const response = await apiClient.get(`/api/v1/agents/${id}`);
    return response.data;
  },

  /**
   * Create new agent
   */
  create: async (data: AgentCreate): Promise<Agent> => {
    const response = await apiClient.post('/api/v1/agents', data);
    return response.data;
  },

  /**
   * Update agent
   */
  update: async (id: string, data: AgentUpdate): Promise<Agent> => {
    const response = await apiClient.patch(`/api/v1/agents/${id}`, data);
    return response.data;
  },

  /**
   * Delete agent
   */
  delete: async (id: string): Promise<void> => {
    await apiClient.delete(`/api/v1/agents/${id}`);
  },

  /**
   * List agent templates
   */
  listTemplates: async (): Promise<AgentTemplate[]> => {
    const response = await apiClient.get('/api/v1/agents/templates');
    return response.data;
  },

  /**
   * Get template by ID
   */
  getTemplate: async (id: string): Promise<AgentTemplate> => {
    const response = await apiClient.get(`/api/v1/agents/templates/${id}`);
    return response.data;
  },

  /**
   * Activate template (create agent from template)
   */
  activateTemplate: async (templateId: string, workspaceId: string): Promise<Agent> => {
    const response = await apiClient.post(`/api/v1/agents/templates/${templateId}/activate`, {
      workspace_id: workspaceId,
    });
    return response.data;
  },

  /**
   * Get agent stats
   */
  getStats: async (id: string): Promise<AgentStats> => {
    const response = await apiClient.get(`/api/v1/agents/${id}/stats`);
    return response.data;
  },
};
