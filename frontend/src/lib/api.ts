/**
 * API Methods
 * Convenience methods for calling backend endpoints
 */

import apiClient from './api/client';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// ============================================
// API METHODS
// ============================================

// Workspaces
export const workspaceApi = {
  list: () => apiClient.get('/api/v1/workspaces'),
  get: (id: string) => apiClient.get(`/api/v1/workspaces/${id}`),
  create: (data: { name: string }) => apiClient.post('/api/v1/workspaces', data),
  update: (id: string, data: Partial<{ name: string }>) => apiClient.patch(`/api/v1/workspaces/${id}`, data),
  delete: (id: string) => apiClient.delete(`/api/v1/workspaces/${id}`),
};

// Folders
export const folderApi = {
  list: (workspaceId: string) => apiClient.get(`/api/v1/workspaces/${workspaceId}/folders`),
  create: (workspaceId: string, data: { name: string; parent_id?: string }) =>
    apiClient.post(`/api/v1/workspaces/${workspaceId}/folders`, data),
  update: (id: string, data: Partial<{ name: string }>) => apiClient.patch(`/api/v1/folders/${id}`, data),
  delete: (id: string) => apiClient.delete(`/api/v1/folders/${id}`),
};

// Files
export const fileApi = {
  list: (folderId: string) => apiClient.get(`/api/v1/folders/${folderId}/files`),
  upload: (folderId: string, files: File[], onProgress?: (progress: number) => void) => {
    const formData = new FormData();
    files.forEach((file) => formData.append('files', file));

    return apiClient.post(`/api/v1/folders/${folderId}/files`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (progressEvent) => {
        if (onProgress && progressEvent.total) {
          const progress = Math.round((progressEvent.loaded * 100) / progressEvent.total);
          onProgress(progress);
        }
      },
    });
  },
  get: (id: string) => apiClient.get(`/api/v1/files/${id}`),
  delete: (id: string) => apiClient.delete(`/api/v1/files/${id}`),
  download: (id: string) => apiClient.get(`/api/v1/files/${id}/download`, { responseType: 'blob' }),
};

// Agents
export const agentApi = {
  list: () => apiClient.get('/api/v1/agents'),
  templates: () => apiClient.get('/api/v1/agents/templates'),
  get: (id: string) => apiClient.get(`/api/v1/agents/${id}`),
  create: (data: any) => apiClient.post('/api/v1/agents', data),
  update: (id: string, data: any) => apiClient.patch(`/api/v1/agents/${id}`, data),
  delete: (id: string) => apiClient.delete(`/api/v1/agents/${id}`),
  clone: (id: string) => apiClient.post(`/api/v1/agents/${id}/clone`),
};

// Integrations
export const integrationApi = {
  list: () => apiClient.get('/api/v1/integrations'),
  get: (id: string) => apiClient.get(`/api/v1/integrations/${id}`),
  create: (data: any) => apiClient.post('/api/v1/integrations', data),
  delete: (id: string) => apiClient.delete(`/api/v1/integrations/${id}`),
  test: (id: string) => apiClient.post(`/api/v1/integrations/${id}/test`),
};

// Chat
export const chatApi = {
  listSessions: () => apiClient.get('/api/v1/chat/sessions'),
  createSession: (data: { agent_id?: string }) => apiClient.post('/api/v1/chat/sessions', data),
  getSession: (id: string) => apiClient.get(`/api/v1/chat/sessions/${id}`),
  deleteSession: (id: string) => apiClient.delete(`/api/v1/chat/sessions/${id}`),
  
  // Send message (streaming)
  sendMessage: async (
    sessionId: string,
    message: string,
    files?: File[],
    onChunk?: (chunk: string) => void,
    onDone?: () => void,
    onError?: (error: Error) => void
  ) => {
    const formData = new FormData();
    formData.append('message', message);
    if (files) {
      files.forEach((file) => formData.append('files', file));
    }

    try {
      const response = await fetch(`${API_URL}/api/v1/chat/sessions/${sessionId}/messages`, {
        method: 'POST',
        body: formData,
        headers: {
          // Auth headers will be added by fetch interceptor if needed
          // Don't set Content-Type - browser will set it with boundary
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      if (!reader) throw new Error('No response body');

      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) {
          onDone?.();
          break;
        }

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6);
            if (data === '[DONE]') {
              onDone?.();
              return;
            }
            try {
              const parsed = JSON.parse(data);
              if (parsed.chunk) {
                onChunk?.(parsed.chunk);
              }
            } catch (e) {
              console.error('Failed to parse SSE data:', e);
            }
          }
        }
      }
    } catch (error) {
      onError?.(error as Error);
    }
  },

  // General chat (no agent)
  generalChat: async (
    message: string,
    files?: File[],
    onChunk?: (chunk: string) => void,
    onDone?: () => void,
    onError?: (error: Error) => void
  ) => {
    const formData = new FormData();
    formData.append('message', message);
    if (files) {
      files.forEach((file) => formData.append('files', file));
    }

    try {
      const authToken = typeof window !== 'undefined' 
        ? localStorage.getItem('auth_token') || ''
        : '';
      
      const response = await fetch(`${API_URL}/api/v1/chat/general`, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${authToken}`,
        },
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      if (!reader) throw new Error('No response body');

      const decoder = new TextDecoder();
      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();
        if (done) {
          onDone?.();
          break;
        }

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6);
            if (data === '[DONE]') {
              onDone?.();
              return;
            }
            try {
              const parsed = JSON.parse(data);
              if (parsed.chunk) {
                onChunk?.(parsed.chunk);
              }
            } catch (e) {
              console.error('Failed to parse SSE data:', e);
            }
          }
        }
      }
    } catch (error) {
      onError?.(error as Error);
    }
  },
};

// User
export const userApi = {
  me: () => apiClient.get('/api/v1/users/me'),
  update: (data: any) => apiClient.patch('/api/v1/users/me', data),
  usage: () => apiClient.get('/api/v1/users/usage'),
};

export default apiClient;
