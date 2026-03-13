/**
 * File Preview Modal
 * Preview files in a modal (PDF, text, images)
 */

import { useEffect, useState } from 'react';
import { File } from '@/lib/files-api';
import { useFile } from '@/hooks/useFiles';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { Download, X, Loader2 } from 'lucide-react';
import { VectorizationStatus } from './VectorizationStatus';
import { formatBytes, formatDate } from '@/lib/utils';

interface FilePreviewModalProps {
  fileId: string | null;
  open: boolean;
  onClose: () => void;
  onDownload?: (fileId: string) => void;
}

export function FilePreviewModal({
  fileId,
  open,
  onClose,
  onDownload,
}: FilePreviewModalProps) {
  const { file, isLoading } = useFile(fileId || '');
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [textContent, setTextContent] = useState<string | null>(null);
  const [previewError, setPreviewError] = useState<string | null>(null);

  useEffect(() => {
    if (!file) return;

    const loadPreview = async () => {
      try {
        setPreviewError(null);

        // For images
        if (file.type.startsWith('image/')) {
          // Get download URL and set as preview
          const response = await fetch(`/api/files/${file.id}/download`);
          const { download_url } = await response.json();
          setPreviewUrl(download_url);
          return;
        }

        // For text files
        if (
          file.type.includes('text') ||
          file.type.includes('markdown') ||
          file.name.endsWith('.md') ||
          file.name.endsWith('.txt')
        ) {
          const response = await fetch(`/api/files/${file.id}/download`);
          const { download_url } = await response.json();
          const textResponse = await fetch(download_url);
          const text = await textResponse.text();
          setTextContent(text);
          return;
        }

        // For PDFs - use iframe
        if (file.type === 'application/pdf' || file.name.endsWith('.pdf')) {
          const response = await fetch(`/api/files/${file.id}/download`);
          const { download_url } = await response.json();
          setPreviewUrl(download_url);
          return;
        }

        // Unsupported type
        setPreviewError('Preview not available for this file type');
      } catch (error) {
        setPreviewError('Failed to load preview');
        console.error('Preview error:', error);
      }
    };

    loadPreview();

    return () => {
      setPreviewUrl(null);
      setTextContent(null);
    };
  }, [file]);

  if (!open || !fileId) return null;

  return (
    <Dialog open={open} onOpenChange={onClose}>
      <DialogContent className="max-w-4xl h-[80vh] flex flex-col">
        <DialogHeader>
          <div className="flex items-start justify-between">
            <div className="flex-1 min-w-0 pr-4">
              <DialogTitle className="truncate">{file?.name}</DialogTitle>
              {file && (
                <DialogDescription className="flex items-center gap-4 mt-2">
                  <span>{formatBytes(file.size)}</span>
                  <span>•</span>
                  <span>{formatDate(file.created_at)}</span>
                  <VectorizationStatus status={file.vector_status} />
                </DialogDescription>
              )}
            </div>
            <div className="flex gap-2">
              {file && onDownload && (
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => onDownload(file.id)}
                >
                  <Download className="h-4 w-4 mr-2" />
                  Download
                </Button>
              )}
            </div>
          </div>
        </DialogHeader>

        {/* Preview Content */}
        <div className="flex-1 overflow-auto border rounded-lg bg-gray-50">
          {isLoading ? (
            <div className="flex items-center justify-center h-full">
              <Loader2 className="w-8 h-8 animate-spin text-gray-400" />
            </div>
          ) : previewError ? (
            <div className="flex flex-col items-center justify-center h-full text-gray-500">
              <p className="text-lg font-medium mb-2">Preview unavailable</p>
              <p className="text-sm">{previewError}</p>
            </div>
          ) : textContent ? (
            <pre className="p-6 text-sm font-mono whitespace-pre-wrap overflow-auto">
              {textContent}
            </pre>
          ) : previewUrl && file?.type.startsWith('image/') ? (
            <div className="flex items-center justify-center h-full p-6">
              <img
                src={previewUrl}
                alt={file.name}
                className="max-w-full max-h-full object-contain"
              />
            </div>
          ) : previewUrl && file?.type === 'application/pdf' ? (
            <iframe
              src={previewUrl}
              className="w-full h-full"
              title={file.name}
            />
          ) : (
            <div className="flex items-center justify-center h-full text-gray-500">
              <p>Loading preview...</p>
            </div>
          )}
        </div>
      </DialogContent>
    </Dialog>
  );
}
