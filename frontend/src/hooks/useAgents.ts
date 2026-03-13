/**
 * Custom hook for agent operations
 */

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { agentsApi, Agent, AgentTemplate, CreateAgentData } from '@/lib/agents-api';
import { toast } from 'sonner';

export function useAgents(workspaceId: string) {
  const queryClient = useQueryClient();

  // Fetch all agents
  const { data, isLoading, error } = useQuery({
    queryKey: ['agents', workspaceId],
    queryFn: () => agentsApi.listAgents(workspaceId),
    enabled: !!workspaceId,
  });

  // Create agent mutation
  const createAgent = useMutation({
    mutationFn: (data: CreateAgentData) => agentsApi.createAgent(workspaceId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agents', workspaceId] });
      toast.success('Agent created successfully');
    },
    onError: (error: Error) => {
      toast.error(`Failed to create agent: ${error.message}`);
    },
  });

  // Update agent mutation
  const updateAgent = useMutation({
    mutationFn: ({ agentId, data }: { agentId: string; data: Partial<CreateAgentData> }) =>
      agentsApi.updateAgent(agentId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agents', workspaceId] });
      toast.success('Agent updated successfully');
    },
    onError: (error: Error) => {
      toast.error(`Failed to update agent: ${error.message}`);
    },
  });

  // Delete agent mutation
  const deleteAgent = useMutation({
    mutationFn: (agentId: string) => agentsApi.deleteAgent(agentId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agents', workspaceId] });
      toast.success('Agent deleted successfully');
    },
    onError: (error: Error) => {
      toast.error(`Failed to delete agent: ${error.message}`);
    },
  });

  // Clone agent mutation
  const cloneAgent = useMutation({
    mutationFn: ({ agentId, name }: { agentId: string; name: string }) =>
      agentsApi.cloneAgent(agentId, name),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agents', workspaceId] });
      toast.success('Agent cloned successfully');
    },
    onError: (error: Error) => {
      toast.error(`Failed to clone agent: ${error.message}`);
    },
  });

  return {
    agents: data || [],
    isLoading,
    error,
    createAgent: createAgent.mutate,
    updateAgent: updateAgent.mutate,
    deleteAgent: deleteAgent.mutate,
    cloneAgent: cloneAgent.mutate,
    isCreating: createAgent.isPending,
    isUpdating: updateAgent.isPending,
    isDeleting: deleteAgent.isPending,
  };
}

export function useAgent(agentId: string) {
  // Fetch single agent
  const { data, isLoading, error } = useQuery({
    queryKey: ['agent', agentId],
    queryFn: () => agentsApi.getAgent(agentId),
    enabled: !!agentId,
  });

  return {
    agent: data,
    isLoading,
    error,
  };
}

export function useAgentStats(agentId: string) {
  // Fetch agent stats
  const { data, isLoading, error } = useQuery({
    queryKey: ['agent-stats', agentId],
    queryFn: () => agentsApi.getAgentStats(agentId),
    enabled: !!agentId,
  });

  return {
    stats: data,
    isLoading,
    error,
  };
}

export function useAgentTemplates(category?: string) {
  // Fetch templates
  const { data, isLoading, error } = useQuery({
    queryKey: ['agent-templates', category],
    queryFn: () => agentsApi.listTemplates(category),
  });

  return {
    templates: data || [],
    isLoading,
    error,
  };
}

export function useCreateFromTemplate(workspaceId: string) {
  const queryClient = useQueryClient();

  const mutation = useMutation({
    mutationFn: ({
      templateId,
      customName,
    }: {
      templateId: string;
      customName?: string;
    }) => agentsApi.createFromTemplate(workspaceId, templateId, customName),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agents', workspaceId] });
      toast.success('Agent created from template');
    },
    onError: (error: Error) => {
      toast.error(`Failed to create agent: ${error.message}`);
    },
  });

  return {
    createFromTemplate: mutation.mutate,
    isCreating: mutation.isPending,
  };
}

export function useUpdateAgentFolders(agentId: string, workspaceId: string) {
  const queryClient = useQueryClient();

  const mutation = useMutation({
    mutationFn: (folderIds: string[]) => agentsApi.updateAgentFolders(agentId, folderIds),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agent', agentId] });
      queryClient.invalidateQueries({ queryKey: ['agents', workspaceId] });
      toast.success('Agent folders updated');
    },
    onError: (error: Error) => {
      toast.error(`Failed to update folders: ${error.message}`);
    },
  });

  return {
    updateFolders: mutation.mutate,
    isUpdating: mutation.isPending,
  };
}

export function useUpdateAgentTools(agentId: string, workspaceId: string) {
  const queryClient = useQueryClient();

  const mutation = useMutation({
    mutationFn: (toolIds: string[]) => agentsApi.updateAgentTools(agentId, toolIds),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agent', agentId] });
      queryClient.invalidateQueries({ queryKey: ['agents', workspaceId] });
      toast.success('Agent tools updated');
    },
    onError: (error: Error) => {
      toast.error(`Failed to update tools: ${error.message}`);
    },
  });

  return {
    updateTools: mutation.mutate,
    isUpdating: mutation.isPending,
  };
}
