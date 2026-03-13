/**
 * Folder API
 * All folder-related endpoints
 */

import apiClient from './client';

export interface Folder {
  id: string;
  name: string;
  workspace_id: string;
  parent_id: string | null;
  path: string;
  file_count: number;
  created_at: string;
  updated_at: string;
}

export interface FolderCreate {
  name: string;
  workspace_id: string;
  parent_id?: string | null;
}

export interface FolderUpdate {
  name: string;
}

export const folderApi = {
  /**
   * List folders in workspace
   */
  list: async (workspaceId: string): Promise<Folder[]> => {
    const response = await apiClient.get('/api/v1/folders', {
      params: { workspace_id: workspaceId },
    });
    return response.data;
  },

  /**
   * Get folder by ID
   */
  get: async (id: string): Promise<Folder> => {
    const response = await apiClient.get(`/api/v1/folders/${id}`);
    return response.data;
  },

  /**
   * Create new folder
   */
  create: async (data: FolderCreate): Promise<Folder> => {
    const response = await apiClient.post('/api/v1/folders', data);
    return response.data;
  },

  /**
   * Update folder
   */
  update: async (id: string, data: FolderUpdate): Promise<Folder> => {
    const response = await apiClient.patch(`/api/v1/folders/${id}`, data);
    return response.data;
  },

  /**
   * Delete folder
   */
  delete: async (id: string): Promise<void> => {
    await apiClient.delete(`/api/v1/folders/${id}`);
  },

  /**
   * Get folder tree (hierarchical structure)
   */
  tree: async (workspaceId: string): Promise<Folder[]> => {
    const response = await apiClient.get('/api/v1/folders/tree', {
      params: { workspace_id: workspaceId },
    });
    return response.data;
  },
};
