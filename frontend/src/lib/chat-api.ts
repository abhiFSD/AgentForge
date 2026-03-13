/**
 * Chat API Client
 * Handles all chat-related API calls including streaming
 */

import { Message, ChatSession, SendMessageRequest, StreamChunk, Agent } from '@/types/api';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/**
 * Helper to get auth token from Clerk
 */
async function getAuthToken(): Promise<string> {
  // In a real app, get from Clerk: const { getToken } = useAuth();
  // For now, return placeholder
  return 'mock-token';
}

/**
 * Base fetch wrapper with auth
 */
async function apiFetch<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const token = await getAuthToken();
  
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
      ...options.headers,
    },
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.message || `API Error: ${response.status}`);
  }

  return response.json();
}

/**
 * Chat Sessions API
 */
export const chatApi = {
  /**
   * List all chat sessions
   */
  async listSessions(): Promise<ChatSession[]> {
    return apiFetch<ChatSession[]>('/api/chat/sessions');
  },

  /**
   * Get a specific session with messages
   */
  async getSession(sessionId: string): Promise<{ session: ChatSession; messages: Message[] }> {
    return apiFetch<{ session: ChatSession; messages: Message[] }>(`/api/chat/sessions/${sessionId}`);
  },

  /**
   * Create a new chat session
   */
  async createSession(data: { title?: string; agentId?: string }): Promise<ChatSession> {
    return apiFetch('/api/chat/sessions', {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },

  /**
   * Update session (e.g., rename)
   */
  async updateSession(sessionId: string, updates: Partial<ChatSession>): Promise<ChatSession> {
    return apiFetch(`/api/chat/sessions/${sessionId}`, {
      method: 'PATCH',
      body: JSON.stringify(updates),
    });
  },

  /**
   * Delete a session
   */
  async deleteSession(sessionId: string): Promise<void> {
    return apiFetch(`/api/chat/sessions/${sessionId}`, {
      method: 'DELETE',
    });
  },

  /**
   * Send a message with streaming response
   * Returns an EventSource for SSE streaming
   */
  async sendMessage(
    request: SendMessageRequest,
    onChunk: (chunk: StreamChunk) => void,
    onComplete: (message: Message) => void,
    onError: (error: Error) => void
  ): Promise<EventSource> {
    const token = await getAuthToken();
    
    // First, send the user message
    const response = await apiFetch<{ messageId: string; sessionId: string }>(
      '/api/chat/messages',
      {
        method: 'POST',
        body: JSON.stringify(request),
      }
    );

    // Then, establish SSE connection for streaming response
    const eventSource = new EventSource(
      `${API_BASE_URL}/api/chat/messages/${response.messageId}/stream?token=${token}`
    );

    eventSource.onmessage = (event) => {
      if (event.data === '[DONE]') {
        eventSource.close();
        return;
      }

      try {
        const chunk: StreamChunk = JSON.parse(event.data);
        
        if (chunk.type === 'error') {
          onError(new Error(chunk.error || 'Unknown error'));
          eventSource.close();
          return;
        }

        if (chunk.type === 'done') {
          if (chunk.metadata?.message) {
            onComplete(chunk.metadata.message as Message);
          }
          eventSource.close();
          return;
        }

        onChunk(chunk);
      } catch (error) {
        console.error('Failed to parse SSE chunk:', error);
      }
    };

    eventSource.onerror = (error) => {
      console.error('SSE error:', error);
      onError(new Error('Streaming connection failed'));
      eventSource.close();
    };

    return eventSource;
  },

  /**
   * Send a message without streaming (for simpler use cases)
   */
  async sendMessageSync(request: SendMessageRequest): Promise<Message> {
    return apiFetch('/api/chat/messages', {
      method: 'POST',
      body: JSON.stringify({ ...request, stream: false }),
    });
  },

  /**
   * Regenerate last assistant message
   */
  async regenerateMessage(sessionId: string, messageId: string): Promise<void> {
    return apiFetch(`/api/chat/sessions/${sessionId}/messages/${messageId}/regenerate`, {
      method: 'POST',
    });
  },

  /**
   * Delete a message
   */
  async deleteMessage(sessionId: string, messageId: string): Promise<void> {
    return apiFetch(`/api/chat/sessions/${sessionId}/messages/${messageId}`, {
      method: 'DELETE',
    });
  },
};

/**
 * Agent API
 */
export const agentApi = {
  /**
   * Get agent details
   */
  async getAgent(agentId: string): Promise<Agent> {
    return apiFetch<Agent>(`/api/agents/${agentId}`);
  },

  /**
   * List user's agents
   */
  async listAgents(): Promise<Agent[]> {
    return apiFetch<Agent[]>('/api/agents');
  },
};

/**
 * File Upload API
 */
export const fileApi = {
  /**
   * Get presigned URL for file upload
   */
  async getUploadUrl(folderId: string, fileName: string, fileType: string) {
    return apiFetch<{ uploadUrl: string; fileId: string; fields: Record<string, string> }>(
      `/api/folders/${folderId}/files/upload-url`,
      {
        method: 'POST',
        body: JSON.stringify({ fileName, fileType }),
      }
    );
  },

  /**
   * Upload file to S3 using presigned URL
   */
  async uploadFile(uploadUrl: string, file: File, fields: Record<string, string>): Promise<void> {
    const formData = new FormData();
    
    // Add fields from presigned URL
    Object.entries(fields).forEach(([key, value]) => {
      formData.append(key, value);
    });
    
    // Add the file
    formData.append('file', file);

    const response = await fetch(uploadUrl, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`Upload failed: ${response.status}`);
    }
  },

  /**
   * Confirm file upload and trigger vectorization
   */
  async confirmUpload(fileId: string) {
    return apiFetch(`/api/files/${fileId}/confirm`, {
      method: 'POST',
    });
  },
};
