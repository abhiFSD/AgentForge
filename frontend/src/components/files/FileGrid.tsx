/**
 * File Grid Component
 * Grid or list view of files
 */

import { File } from '@/lib/files-api';
import { FileCard } from './FileCard';
import { LayoutGrid, List, Loader2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { useState } from 'react';
import { cn } from '@/lib/utils';

interface FileGridProps {
  files: File[];
  isLoading?: boolean;
  onFileClick?: (file: File) => void;
  onFileDelete?: (fileId: string) => void;
  onFileDownload?: (fileId: string) => void;
  selectedFileIds?: string[];
  onSelectionChange?: (fileIds: string[]) => void;
  className?: string;
}

export function FileGrid({
  files,
  isLoading,
  onFileClick,
  onFileDelete,
  onFileDownload,
  selectedFileIds = [],
  onSelectionChange,
  className,
}: FileGridProps) {
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-8 h-8 animate-spin text-gray-400" />
      </div>
    );
  }

  if (files.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-64 text-gray-500">
        <LayoutGrid className="w-16 h-16 mb-4 text-gray-300" />
        <p className="text-lg font-medium">No files yet</p>
        <p className="text-sm">Upload files to get started</p>
      </div>
    );
  }

  return (
    <div className={cn('space-y-4', className)}>
      {/* View Toggle */}
      <div className="flex items-center justify-between">
        <p className="text-sm text-gray-600">
          {files.length} {files.length === 1 ? 'file' : 'files'}
        </p>
        <div className="flex gap-1 border rounded-lg p-1">
          <Button
            variant={viewMode === 'grid' ? 'secondary' : 'ghost'}
            size="sm"
            onClick={() => setViewMode('grid')}
            className="h-8 px-3"
          >
            <LayoutGrid className="w-4 h-4" />
          </Button>
          <Button
            variant={viewMode === 'list' ? 'secondary' : 'ghost'}
            size="sm"
            onClick={() => setViewMode('list')}
            className="h-8 px-3"
          >
            <List className="w-4 h-4" />
          </Button>
        </div>
      </div>

      {/* File Grid/List */}
      {viewMode === 'grid' ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {files.map((file) => (
            <FileCard
              key={file.id}
              file={file}
              onClick={() => onFileClick?.(file)}
              onDelete={onFileDelete}
              onDownload={onFileDownload}
              selected={selectedFileIds.includes(file.id)}
            />
          ))}
        </div>
      ) : (
        <div className="space-y-2">
          {files.map((file) => (
            <FileCard
              key={file.id}
              file={file}
              onClick={() => onFileClick?.(file)}
              onDelete={onFileDelete}
              onDownload={onFileDownload}
              selected={selectedFileIds.includes(file.id)}
              className="flex-row items-center"
            />
          ))}
        </div>
      )}
    </div>
  );
}
