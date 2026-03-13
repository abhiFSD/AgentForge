/**
 * Integration API
 * OAuth integrations and external services
 */

import apiClient from './client';

export interface Integration {
  id: string;
  type: string;
  name: string;
  config: Record<string, any>;
  status: 'active' | 'error' | 'pending' | 'revoked';
  error_message: string | null;
  user_id: string;
  connected_at: string;
  last_used_at: string | null;
}

export interface IntegrationCreate {
  type: string;
  name: string;
  config: Record<string, any>;
}

export interface IntegrationUpdate {
  name?: string;
  config?: Record<string, any>;
}

export interface OAuthInitResponse {
  auth_url: string;
  state: string;
}

export interface OAuthCallbackRequest {
  code: string;
  state: string;
}

export interface TestConnectionResponse {
  success: boolean;
  message: string;
  details?: any;
}

export const integrationApi = {
  /**
   * List user's integrations
   */
  list: async (): Promise<Integration[]> => {
    const response = await apiClient.get('/api/v1/integrations');
    return response.data;
  },

  /**
   * Get integration by ID
   */
  get: async (id: string): Promise<Integration> => {
    const response = await apiClient.get(`/api/v1/integrations/${id}`);
    return response.data;
  },

  /**
   * Create integration (manual config)
   */
  create: async (data: IntegrationCreate): Promise<Integration> => {
    const response = await apiClient.post('/api/v1/integrations', data);
    return response.data;
  },

  /**
   * Update integration
   */
  update: async (id: string, data: IntegrationUpdate): Promise<Integration> => {
    const response = await apiClient.patch(`/api/v1/integrations/${id}`, data);
    return response.data;
  },

  /**
   * Delete integration
   */
  delete: async (id: string): Promise<void> => {
    await apiClient.delete(`/api/v1/integrations/${id}`);
  },

  /**
   * Initialize OAuth flow
   */
  initOAuth: async (type: string): Promise<OAuthInitResponse> => {
    const response = await apiClient.post('/api/v1/integrations/oauth/init', { type });
    return response.data;
  },

  /**
   * Complete OAuth callback
   */
  completeOAuth: async (data: OAuthCallbackRequest): Promise<Integration> => {
    const response = await apiClient.post('/api/v1/integrations/oauth/callback', data);
    return response.data;
  },

  /**
   * Test integration connection
   */
  testConnection: async (id: string): Promise<TestConnectionResponse> => {
    const response = await apiClient.post(`/api/v1/integrations/${id}/test`);
    return response.data;
  },

  /**
   * Revoke integration
   */
  revoke: async (id: string): Promise<void> => {
    await apiClient.post(`/api/v1/integrations/${id}/revoke`);
  },

  /**
   * Refresh OAuth token
   */
  refreshToken: async (id: string): Promise<Integration> => {
    const response = await apiClient.post(`/api/v1/integrations/${id}/refresh`);
    return response.data;
  },
};
