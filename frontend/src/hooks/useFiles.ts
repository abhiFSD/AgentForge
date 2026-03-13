/**
 * Custom hook for file operations
 * Manages file and folder state with React Query
 */

import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { filesApi, File, Folder, FolderTree } from '@/lib/files-api';
import { toast } from 'sonner';

export function useFiles(folderId: string) {
  const queryClient = useQueryClient();

  // Fetch files in folder
  const { data, isLoading, error } = useQuery({
    queryKey: ['files', folderId],
    queryFn: () => filesApi.getFiles(folderId),
    enabled: !!folderId,
  });

  // Delete file mutation
  const deleteFile = useMutation({
    mutationFn: (fileId: string) => filesApi.deleteFile(fileId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['files', folderId] });
      toast.success('File deleted successfully');
    },
    onError: (error: Error) => {
      toast.error(`Failed to delete file: ${error.message}`);
    },
  });

  // Download file
  const downloadFile = useMutation({
    mutationFn: async (fileId: string) => {
      const { download_url } = await filesApi.getDownloadUrl(fileId);
      window.open(download_url, '_blank');
    },
    onError: (error: Error) => {
      toast.error(`Failed to download file: ${error.message}`);
    },
  });

  return {
    files: data?.files || [],
    totalFiles: data?.total || 0,
    isLoading,
    error,
    deleteFile: deleteFile.mutate,
    downloadFile: downloadFile.mutate,
    isDeleting: deleteFile.isPending,
  };
}

export function useFolders(workspaceId: string) {
  const queryClient = useQueryClient();

  // Fetch folder tree
  const { data, isLoading, error } = useQuery({
    queryKey: ['folders', workspaceId],
    queryFn: () => filesApi.getFolders(workspaceId),
    enabled: !!workspaceId,
  });

  // Create folder mutation
  const createFolder = useMutation({
    mutationFn: ({
      name,
      parentId,
    }: {
      name: string;
      parentId?: string;
    }) => filesApi.createFolder(workspaceId, name, parentId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['folders', workspaceId] });
      toast.success('Folder created successfully');
    },
    onError: (error: Error) => {
      toast.error(`Failed to create folder: ${error.message}`);
    },
  });

  // Rename folder mutation
  const renameFolder = useMutation({
    mutationFn: ({ folderId, name }: { folderId: string; name: string }) =>
      filesApi.updateFolder(folderId, { name }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['folders', workspaceId] });
      toast.success('Folder renamed successfully');
    },
    onError: (error: Error) => {
      toast.error(`Failed to rename folder: ${error.message}`);
    },
  });

  // Delete folder mutation
  const deleteFolder = useMutation({
    mutationFn: (folderId: string) => filesApi.deleteFolder(folderId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['folders', workspaceId] });
      toast.success('Folder deleted successfully');
    },
    onError: (error: Error) => {
      toast.error(`Failed to delete folder: ${error.message}`);
    },
  });

  // Move folder mutation
  const moveFolder = useMutation({
    mutationFn: ({
      folderId,
      parentId,
    }: {
      folderId: string;
      parentId: string | null;
    }) => filesApi.updateFolder(folderId, { parent_id: parentId }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['folders', workspaceId] });
      toast.success('Folder moved successfully');
    },
    onError: (error: Error) => {
      toast.error(`Failed to move folder: ${error.message}`);
    },
  });

  return {
    folders: data || [],
    isLoading,
    error,
    createFolder: createFolder.mutate,
    renameFolder: renameFolder.mutate,
    deleteFolder: deleteFolder.mutate,
    moveFolder: moveFolder.mutate,
    isCreating: createFolder.isPending,
  };
}

export function useFile(fileId: string) {
  // Fetch single file details
  const { data, isLoading, error } = useQuery({
    queryKey: ['file', fileId],
    queryFn: () => filesApi.getFile(fileId),
    enabled: !!fileId,
  });

  return {
    file: data,
    isLoading,
    error,
  };
}

export function useVectorStatus(fileId: string, pollInterval = 5000) {
  // Poll vectorization status
  const { data, isLoading } = useQuery({
    queryKey: ['vector-status', fileId],
    queryFn: () => filesApi.getVectorStatus(fileId),
    enabled: !!fileId,
    refetchInterval: (data) => {
      // Stop polling if status is ready or error
      if (data?.status === 'ready' || data?.status === 'error') {
        return false;
      }
      return pollInterval;
    },
  });

  return {
    status: data?.status || 'pending',
    progress: data?.progress,
    error: data?.error,
    chunkCount: data?.chunk_count,
    isLoading,
  };
}
