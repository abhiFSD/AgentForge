/**
 * File Explorer Component
 * Main file manager interface with sidebar and content area
 */

import { useState } from 'react';
import { FolderTree } from './FolderTree';
import { FileGrid } from './FileGrid';
import { FileUploader } from './FileUploader';
import { FilePreviewModal } from './FilePreviewModal';
import { useFiles, useFolders } from '@/hooks/useFiles';
import { File } from '@/lib/files-api';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Upload, FolderPlus } from 'lucide-react';
import { cn } from '@/lib/utils';

interface FileExplorerProps {
  workspaceId: string;
  initialFolderId?: string;
  className?: string;
}

export function FileExplorer({
  workspaceId,
  initialFolderId,
  className,
}: FileExplorerProps) {
  const [selectedFolderId, setSelectedFolderId] = useState<string | null>(
    initialFolderId || null
  );
  const [showUploader, setShowUploader] = useState(false);
  const [previewFileId, setPreviewFileId] = useState<string | null>(null);

  const {
    folders,
    isLoading: foldersLoading,
    createFolder,
    renameFolder,
    deleteFolder,
  } = useFolders(workspaceId);

  const {
    files,
    isLoading: filesLoading,
    deleteFile,
    downloadFile,
  } = useFiles(selectedFolderId || '');

  const handleFileClick = (file: File) => {
    setPreviewFileId(file.id);
  };

  const handleCreateFolder = (parentId: string | null, name: string) => {
    createFolder({ name, parentId });
  };

  const handleRenameFolder = (folderId: string, name: string) => {
    renameFolder({ folderId, name });
  };

  const handleDeleteFolder = (folderId: string) => {
    deleteFolder(folderId);
    if (selectedFolderId === folderId) {
      setSelectedFolderId(null);
    }
  };

  return (
    <div className={cn('flex gap-6 h-full', className)}>
      {/* Sidebar - Folder Tree */}
      <Card className="w-64 flex-shrink-0 p-4 overflow-auto">
        <div className="mb-4">
          <h2 className="text-lg font-semibold text-gray-900">Folders</h2>
        </div>
        <FolderTree
          folders={folders}
          activeFolderId={selectedFolderId || undefined}
          onSelect={setSelectedFolderId}
          onCreateFolder={handleCreateFolder}
          onRenameFolder={handleRenameFolder}
          onDeleteFolder={handleDeleteFolder}
        />
      </Card>

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col gap-4 min-w-0">
        {/* Header Actions */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Files</h1>
            {selectedFolderId && (
              <p className="text-sm text-gray-500 mt-1">
                {folders.find((f) => f.id === selectedFolderId)?.name || 'All Files'}
              </p>
            )}
          </div>
          <div className="flex gap-2">
            <Button
              variant="outline"
              onClick={() => {
                const name = prompt('Enter folder name:');
                if (name) createFolder({ name, parentId: selectedFolderId });
              }}
            >
              <FolderPlus className="h-4 w-4 mr-2" />
              New Folder
            </Button>
            <Button onClick={() => setShowUploader(!showUploader)}>
              <Upload className="h-4 w-4 mr-2" />
              Upload Files
            </Button>
          </div>
        </div>

        {/* Upload Area */}
        {showUploader && selectedFolderId && (
          <FileUploader
            folderId={selectedFolderId}
            onUploadComplete={() => setShowUploader(false)}
          />
        )}

        {/* File Grid */}
        {selectedFolderId ? (
          <FileGrid
            files={files}
            isLoading={filesLoading}
            onFileClick={handleFileClick}
            onFileDelete={deleteFile}
            onFileDownload={downloadFile}
          />
        ) : (
          <Card className="flex items-center justify-center h-64 text-gray-500">
            <div className="text-center">
              <FolderPlus className="mx-auto h-16 w-16 text-gray-300 mb-4" />
              <p className="text-lg font-medium">Select a folder</p>
              <p className="text-sm">Choose a folder from the sidebar to view files</p>
            </div>
          </Card>
        )}
      </div>

      {/* File Preview Modal */}
      <FilePreviewModal
        fileId={previewFileId}
        open={!!previewFileId}
        onClose={() => setPreviewFileId(null)}
        onDownload={downloadFile}
      />
    </div>
  );
}
