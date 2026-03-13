/**
 * Workspace API
 * All workspace-related endpoints
 */

import apiClient from './client';

export interface Workspace {
  id: string;
  name: string;
  user_id: string;
  created_at: string;
  updated_at: string;
}

export interface WorkspaceCreate {
  name: string;
}

export interface WorkspaceUpdate {
  name: string;
}

export const workspaceApi = {
  /**
   * List all workspaces for current user
   */
  list: async (): Promise<Workspace[]> => {
    const response = await apiClient.get('/api/v1/workspaces');
    return response.data;
  },

  /**
   * Get workspace by ID
   */
  get: async (id: string): Promise<Workspace> => {
    const response = await apiClient.get(`/api/v1/workspaces/${id}`);
    return response.data;
  },

  /**
   * Create new workspace
   */
  create: async (data: WorkspaceCreate): Promise<Workspace> => {
    const response = await apiClient.post('/api/v1/workspaces', data);
    return response.data;
  },

  /**
   * Update workspace
   */
  update: async (id: string, data: WorkspaceUpdate): Promise<Workspace> => {
    const response = await apiClient.patch(`/api/v1/workspaces/${id}`, data);
    return response.data;
  },

  /**
   * Delete workspace
   */
  delete: async (id: string): Promise<void> => {
    await apiClient.delete(`/api/v1/workspaces/${id}`);
  },
};
