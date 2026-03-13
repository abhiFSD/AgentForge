/**
 * File Uploader Component
 * Drag & drop file upload with progress tracking
 */

import { useCallback, useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, X, CheckCircle2, AlertCircle, Loader2 } from 'lucide-react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { useUpload, UploadProgress } from '@/hooks/useUpload';
import { cn, formatBytes } from '@/lib/utils';

interface FileUploaderProps {
  folderId: string;
  accept?: string;
  maxSize?: number; // in bytes
  maxFiles?: number;
  onUploadComplete?: (fileIds: string[]) => void;
  className?: string;
}

export function FileUploader({
  folderId,
  accept = '.pdf,.txt,.doc,.docx,.csv,.xlsx,.md',
  maxSize = 100 * 1024 * 1024, // 100MB default
  maxFiles = 10,
  onUploadComplete,
  className,
}: FileUploaderProps) {
  const { uploads, uploadMultiple, clearUpload, hasActiveUploads } = useUpload(folderId);
  const [error, setError] = useState<string | null>(null);

  const onDrop = useCallback(
    (acceptedFiles: File[], rejectedFiles: any[]) => {
      setError(null);

      if (rejectedFiles.length > 0) {
        const errors = rejectedFiles.map((f) => f.errors[0].message).join(', ');
        setError(errors);
        return;
      }

      if (acceptedFiles.length > maxFiles) {
        setError(`Maximum ${maxFiles} files allowed at once`);
        return;
      }

      uploadMultiple(acceptedFiles).then(() => {
        const completedIds = uploads
          .filter((u) => u.status === 'complete')
          .map((u) => u.fileId);
        if (completedIds.length > 0) {
          onUploadComplete?.(completedIds);
        }
      });
    },
    [uploadMultiple, maxFiles, uploads, onUploadComplete]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: accept
      .split(',')
      .reduce((acc, ext) => ({ ...acc, [ext.trim()]: [] }), {}),
    maxSize,
    maxFiles,
    disabled: hasActiveUploads,
  });

  return (
    <div className={cn('space-y-4', className)}>
      {/* Dropzone */}
      <Card
        {...getRootProps()}
        className={cn(
          'border-2 border-dashed p-8 text-center cursor-pointer transition-all',
          isDragActive && 'border-primary bg-primary/5',
          hasActiveUploads && 'opacity-50 cursor-not-allowed',
          !isDragActive && 'hover:border-gray-400 hover:bg-gray-50'
        )}
      >
        <input {...getInputProps()} />
        <Upload
          className={cn(
            'mx-auto h-12 w-12 mb-4',
            isDragActive ? 'text-primary' : 'text-gray-400'
          )}
        />
        {isDragActive ? (
          <p className="text-lg font-medium text-primary">Drop files here...</p>
        ) : (
          <>
            <p className="text-lg font-medium text-gray-900 mb-1">
              Drag & drop files here
            </p>
            <p className="text-sm text-gray-500 mb-4">
              or click to browse your computer
            </p>
            <p className="text-xs text-gray-400">
              Supported: PDF, DOC, TXT, CSV, Excel, Markdown (max {formatBytes(maxSize)})
            </p>
          </>
        )}
      </Card>

      {/* Error Message */}
      {error && (
        <div className="flex items-center gap-2 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
          <AlertCircle className="h-4 w-4 flex-shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Upload Progress List */}
      {uploads.length > 0 && (
        <div className="space-y-2">
          <h4 className="text-sm font-medium text-gray-900">Uploading files</h4>
          {uploads.map((upload) => (
            <UploadProgressItem
              key={upload.fileId}
              upload={upload}
              onClear={clearUpload}
            />
          ))}
        </div>
      )}
    </div>
  );
}

function UploadProgressItem({
  upload,
  onClear,
}: {
  upload: UploadProgress;
  onClear: (fileId: string) => void;
}) {
  const statusIcons = {
    pending: Loader2,
    uploading: Loader2,
    processing: Loader2,
    complete: CheckCircle2,
    error: AlertCircle,
  };

  const Icon = statusIcons[upload.status];

  return (
    <Card className="p-4">
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2 flex-1 min-w-0">
          <Icon
            className={cn(
              'h-4 w-4 flex-shrink-0',
              upload.status === 'uploading' && 'animate-spin text-blue-600',
              upload.status === 'processing' && 'animate-spin text-yellow-600',
              upload.status === 'complete' && 'text-green-600',
              upload.status === 'error' && 'text-red-600'
            )}
          />
          <span className="text-sm font-medium truncate">{upload.fileName}</span>
        </div>
        {(upload.status === 'complete' || upload.status === 'error') && (
          <Button
            variant="ghost"
            size="sm"
            onClick={() => onClear(upload.fileId)}
            className="h-6 w-6 p-0"
          >
            <X className="h-4 w-4" />
          </Button>
        )}
      </div>

      {upload.status === 'uploading' && (
        <Progress value={upload.progress} className="h-1.5" />
      )}

      {upload.status === 'error' && upload.error && (
        <p className="text-xs text-red-600 mt-1">{upload.error}</p>
      )}

      {upload.status === 'complete' && (
        <p className="text-xs text-green-600 mt-1">Upload complete</p>
      )}

      {upload.status === 'processing' && (
        <p className="text-xs text-yellow-600 mt-1">Processing file...</p>
      )}
    </Card>
  );
}
