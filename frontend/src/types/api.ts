/**
 * API Types
 * Shared TypeScript types for API responses
 */

// Re-export all types from API modules
export type {
  Workspace,
  WorkspaceCreate,
  WorkspaceUpdate,
} from '@/lib/api/workspaces';

export type {
  Folder,
  FolderCreate,
  FolderUpdate,
} from '@/lib/api/folders';

export type {
  File,
  FileUploadResponse,
} from '@/lib/api/files';

export type {
  Agent,
  AgentTemplate,
  AgentCreate,
  AgentUpdate,
  AgentStats,
} from '@/lib/api/agents';

export type {
  ChatSession,
  ChatMessage,
  ToolCall,
  Source,
  SendMessageRequest,
  SendMessageResponse,
  StreamChunk,
} from '@/lib/api/chat';

export type {
  Integration,
  IntegrationCreate,
  IntegrationUpdate,
  OAuthInitResponse,
  OAuthCallbackRequest,
  TestConnectionResponse,
} from '@/lib/api/integrations';

/**
 * Common API response types
 */

export interface ApiError {
  error: {
    code: string;
    message: string;
    request_id?: string;
    details?: any;
  };
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  has_next: boolean;
}

export interface HealthCheckResponse {
  status: 'healthy' | 'degraded' | 'unhealthy';
  version: string;
  timestamp: string;
  services: {
    database: 'healthy' | 'unhealthy';
    qdrant: 'healthy' | 'unhealthy';
    redis?: 'healthy' | 'unhealthy';
  };
}

/**
 * User types
 */

export interface User {
  id: string;
  email: string;
  name: string;
  avatar_url?: string;
  language: string;
  plan: 'free' | 'starter' | 'pro' | 'enterprise';
  google_id?: string;
  created_at: string;
  updated_at: string;
}

export interface Usage {
  user_id: string;
  date: string;
  messages_sent: number;
  tokens_used: number;
  storage_used: number;
  plan_limits: {
    messages_per_day: number;
    storage_mb: number;
  };
}

/**
 * Tool types
 */

export interface Tool {
  id: string;
  name: string;
  description: string;
  category: string;
  requires_integration?: string;
  requires_pro?: boolean;
  parameters?: Record<string, any>;
}

/**
 * Rate limit headers
 */

export interface RateLimitInfo {
  limit: number;
  remaining: number;
  reset: number;
}
