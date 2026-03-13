/**
 * Workspace Hooks
 * React Query hooks for workspace operations
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { workspaceApi, Workspace, WorkspaceCreate, WorkspaceUpdate } from '@/lib/api';
import { queryKeys } from '@/lib/query';
import { toast } from '@/components/ui/Toast';

/**
 * List workspaces
 */
export function useWorkspaces() {
  return useQuery({
    queryKey: queryKeys.workspaces.all,
    queryFn: workspaceApi.list,
  });
}

/**
 * Get single workspace
 */
export function useWorkspace(id: string) {
  return useQuery({
    queryKey: queryKeys.workspaces.detail(id),
    queryFn: () => workspaceApi.get(id),
    enabled: !!id,
  });
}

/**
 * Create workspace
 */
export function useCreateWorkspace() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: WorkspaceCreate) => workspaceApi.create(data),
    onSuccess: (newWorkspace) => {
      // Invalidate workspace list
      queryClient.invalidateQueries({ queryKey: queryKeys.workspaces.all });
      toast.success('Workspace created', `${newWorkspace.name} has been created`);
    },
    onError: (error: any) => {
      toast.error('Failed to create workspace', error.message);
    },
  });
}

/**
 * Update workspace
 */
export function useUpdateWorkspace() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: WorkspaceUpdate }) =>
      workspaceApi.update(id, data),
    onSuccess: (updatedWorkspace) => {
      // Invalidate workspace list and detail
      queryClient.invalidateQueries({ queryKey: queryKeys.workspaces.all });
      queryClient.invalidateQueries({ queryKey: queryKeys.workspaces.detail(updatedWorkspace.id) });
      toast.success('Workspace updated');
    },
    onError: (error: any) => {
      toast.error('Failed to update workspace', error.message);
    },
  });
}

/**
 * Delete workspace
 */
export function useDeleteWorkspace() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: string) => workspaceApi.delete(id),
    onSuccess: (_, deletedId) => {
      // Remove from cache
      queryClient.invalidateQueries({ queryKey: queryKeys.workspaces.all });
      queryClient.removeQueries({ queryKey: queryKeys.workspaces.detail(deletedId) });
      toast.success('Workspace deleted');
    },
    onError: (error: any) => {
      toast.error('Failed to delete workspace', error.message);
    },
  });
}
