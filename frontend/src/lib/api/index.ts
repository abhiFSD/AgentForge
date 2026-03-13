/**
 * API Index
 * Export all API modules
 */

export * from './client';
export * from './workspaces';
export * from './folders';
export * from './files';
export * from './agents';
export * from './chat';
export * from './integrations';

// Re-export as grouped object for convenience
import { workspaceApi } from './workspaces';
import { folderApi } from './folders';
import { fileApi } from './files';
import { agentApi } from './agents';
import { chatApi } from './chat';
import { integrationApi } from './integrations';

export const api = {
  workspaces: workspaceApi,
  folders: folderApi,
  files: fileApi,
  agents: agentApi,
  chat: chatApi,
  integrations: integrationApi,
};
