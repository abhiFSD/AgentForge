/**
 * React Query Configuration
 * Query client with default options
 */

import { QueryClient } from '@tanstack/react-query';

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      // Stale time: how long data is considered fresh
      staleTime: 1 * 60 * 1000, // 1 minute

      // Cache time: how long inactive queries stay in cache
      gcTime: 5 * 60 * 1000, // 5 minutes (formerly cacheTime)

      // Retry configuration
      retry: (failureCount, error: any) => {
        // Don't retry on auth errors
        if (error?.response?.status === 401) {
          return false;
        }
        // Don't retry on client errors (4xx)
        if (error?.response?.status >= 400 && error?.response?.status < 500) {
          return false;
        }
        // Retry up to 2 times on server errors
        return failureCount < 2;
      },

      // Retry delay with exponential backoff
      retryDelay: (attemptIndex) => Math.min(1000 * 2 ** attemptIndex, 30000),

      // Refetch on window focus (disable for chat sessions)
      refetchOnWindowFocus: false,

      // Refetch on reconnect
      refetchOnReconnect: true,

      // Don't refetch on mount if data is fresh
      refetchOnMount: true,
    },

    mutations: {
      // Retry mutations once on network errors
      retry: (failureCount, error: any) => {
        if (error?.message?.includes('Network error')) {
          return failureCount < 1;
        }
        return false;
      },

      // Mutation error handling
      onError: (error: any) => {
        console.error('[Mutation Error]', error);
        // Errors are handled by individual mutations with toast notifications
      },
    },
  },
});

/**
 * Query Keys
 * Centralized query key factory for consistency
 */
export const queryKeys = {
  // Workspaces
  workspaces: {
    all: ['workspaces'] as const,
    detail: (id: string) => ['workspaces', id] as const,
  },

  // Folders
  folders: {
    all: (workspaceId: string) => ['folders', workspaceId] as const,
    tree: (workspaceId: string) => ['folders', workspaceId, 'tree'] as const,
    detail: (id: string) => ['folders', id] as const,
  },

  // Files
  files: {
    all: (folderId: string) => ['files', folderId] as const,
    detail: (id: string) => ['files', id] as const,
    vectorStatus: (id: string) => ['files', id, 'vector-status'] as const,
  },

  // Agents
  agents: {
    all: (workspaceId: string) => ['agents', workspaceId] as const,
    detail: (id: string) => ['agents', id] as const,
    stats: (id: string) => ['agents', id, 'stats'] as const,
    templates: ['agent-templates'] as const,
    template: (id: string) => ['agent-templates', id] as const,
  },

  // Chat
  chat: {
    sessions: (agentId?: string) =>
      agentId ? (['chat-sessions', agentId] as const) : (['chat-sessions'] as const),
    session: (id: string) => ['chat-sessions', id] as const,
    messages: (sessionId: string) => ['chat-messages', sessionId] as const,
  },

  // Integrations
  integrations: {
    all: ['integrations'] as const,
    detail: (id: string) => ['integrations', id] as const,
  },
};
