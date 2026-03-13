/**
 * Folder View Page
 * View files within a specific folder
 */

'use client';

import { useParams } from 'next/navigation';
import { FileExplorer } from '@/components/files/FileExplorer';
import { useWorkspace } from '@/hooks/useWorkspace';
import { Loader2 } from 'lucide-react';

export default function FolderPage() {
  const params = useParams();
  const folderId = params.folderId as string;
  const { workspace, isLoading } = useWorkspace();

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <Loader2 className="w-8 h-8 animate-spin text-gray-400" />
      </div>
    );
  }

  if (!workspace) {
    return (
      <div className="flex flex-col items-center justify-center h-full text-gray-500">
        <p className="text-lg font-medium">No workspace selected</p>
        <p className="text-sm">Please select or create a workspace</p>
      </div>
    );
  }

  return (
    <div className="h-full p-6">
      <FileExplorer workspaceId={workspace.id} initialFolderId={folderId} />
    </div>
  );
}
