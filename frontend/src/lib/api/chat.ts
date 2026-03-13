/**
 * Chat API
 * Chat sessions, messages, and SSE streaming
 */

import apiClient from './client';

export interface ChatSession {
  id: string;
  title: string;
  agent_id: string | null;
  user_id: string;
  message_count: number;
  last_message_at: string;
  created_at: string;
  updated_at: string;
}

export interface ChatMessage {
  id: string;
  session_id: string;
  role: 'user' | 'assistant' | 'tool';
  content: string;
  tool_calls: ToolCall[] | null;
  sources: Source[] | null;
  tokens_used: number;
  created_at: string;
}

export interface ToolCall {
  id: string;
  name: string;
  arguments: Record<string, any>;
  result?: any;
  status: 'running' | 'success' | 'error';
  error?: string;
}

export interface Source {
  id: string;
  file_name: string;
  snippet: string;
  page?: number;
  score?: number;
}

export interface SendMessageRequest {
  session_id?: string; // Omit to create new session
  agent_id?: string; // Null for general chat
  message: string;
  file_ids?: string[]; // Attach files to message
}

export interface SendMessageResponse {
  session_id: string;
  message: ChatMessage;
}

export interface StreamChunk {
  type: 'token' | 'tool_call' | 'source' | 'done' | 'error';
  content?: string;
  tool_call?: ToolCall;
  source?: Source;
  error?: string;
}

export const chatApi = {
  /**
   * List chat sessions
   */
  listSessions: async (agentId?: string): Promise<ChatSession[]> => {
    const response = await apiClient.get('/api/v1/chat/sessions', {
      params: agentId ? { agent_id: agentId } : undefined,
    });
    return response.data;
  },

  /**
   * Get session by ID
   */
  getSession: async (id: string): Promise<ChatSession> => {
    const response = await apiClient.get(`/api/v1/chat/sessions/${id}`);
    return response.data;
  },

  /**
   * Get messages in session
   */
  getMessages: async (sessionId: string): Promise<ChatMessage[]> => {
    const response = await apiClient.get(`/api/v1/chat/sessions/${sessionId}/messages`);
    return response.data;
  },

  /**
   * Send message (non-streaming)
   */
  sendMessage: async (data: SendMessageRequest): Promise<SendMessageResponse> => {
    const response = await apiClient.post('/api/v1/chat/message', data);
    return response.data;
  },

  /**
   * Send message with streaming
   * Returns EventSource for Server-Sent Events
   */
  sendMessageStream: async (
    data: SendMessageRequest,
    onChunk: (chunk: StreamChunk) => void,
    onError: (error: Error) => void,
    onComplete: () => void
  ): Promise<{ sessionId: string; messageId: string; close: () => void }> => {
    // Get auth token from Cognito session
    const { fetchAuthSession } = await import('aws-amplify/auth');
    const session = await fetchAuthSession();
    const token = session.tokens?.accessToken?.toString();
    
    if (!token) {
      throw new Error('Not authenticated');
    }

    const baseUrl = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
    const url = new URL('/api/v1/chat/stream', baseUrl);

    // Create EventSource for SSE
    const eventSource = new EventSource(url.toString());

    let sessionId = '';
    let messageId = '';

    eventSource.onopen = () => {
      // Send initial message via POST
      fetch(`${baseUrl}/api/v1/chat/stream`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(data),
      }).catch((error) => {
        console.error('Failed to initiate stream:', error);
        onError(error);
        eventSource.close();
      });
    };

    eventSource.addEventListener('session', (event: MessageEvent) => {
      const data = JSON.parse(event.data);
      sessionId = data.session_id;
      messageId = data.message_id;
    });

    eventSource.addEventListener('token', (event: MessageEvent) => {
      const data = JSON.parse(event.data);
      onChunk({ type: 'token', content: data.content });
    });

    eventSource.addEventListener('tool_call', (event: MessageEvent) => {
      const data = JSON.parse(event.data);
      onChunk({ type: 'tool_call', tool_call: data.tool_call });
    });

    eventSource.addEventListener('source', (event: MessageEvent) => {
      const data = JSON.parse(event.data);
      onChunk({ type: 'source', source: data.source });
    });

    eventSource.addEventListener('done', () => {
      onChunk({ type: 'done' });
      onComplete();
      eventSource.close();
    });

    eventSource.addEventListener('error', (event: MessageEvent) => {
      const data = JSON.parse(event.data);
      onChunk({ type: 'error', error: data.error });
      onError(new Error(data.error));
      eventSource.close();
    });

    eventSource.onerror = (error) => {
      console.error('EventSource error:', error);
      onError(new Error('Stream connection failed'));
      eventSource.close();
    };

    return {
      sessionId,
      messageId,
      close: () => eventSource.close(),
    };
  },

  /**
   * Update session title
   */
  updateSessionTitle: async (sessionId: string, title: string): Promise<ChatSession> => {
    const response = await apiClient.patch(`/api/v1/chat/sessions/${sessionId}`, { title });
    return response.data;
  },

  /**
   * Delete session
   */
  deleteSession: async (sessionId: string): Promise<void> => {
    await apiClient.delete(`/api/v1/chat/sessions/${sessionId}`);
  },

  /**
   * Regenerate last message
   */
  regenerate: async (sessionId: string): Promise<SendMessageResponse> => {
    const response = await apiClient.post(`/api/v1/chat/sessions/${sessionId}/regenerate`);
    return response.data;
  },
};
