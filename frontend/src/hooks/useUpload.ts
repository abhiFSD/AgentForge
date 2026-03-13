/**
 * Custom hook for file upload with progress tracking
 */

import { useState, useCallback } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { filesApi } from '@/lib/files-api';
import { toast } from 'sonner';

export interface UploadProgress {
  fileId: string;
  fileName: string;
  progress: number;
  status: 'pending' | 'uploading' | 'processing' | 'complete' | 'error';
  error?: string;
}

export function useUpload(folderId: string) {
  const queryClient = useQueryClient();
  const [uploads, setUploads] = useState<Map<string, UploadProgress>>(new Map());

  const updateUploadProgress = useCallback(
    (fileId: string, updates: Partial<UploadProgress>) => {
      setUploads((prev) => {
        const updated = new Map(prev);
        const current = updated.get(fileId);
        if (current) {
          updated.set(fileId, { ...current, ...updates });
        }
        return updated;
      });
    },
    []
  );

  const uploadFile = useCallback(
    async (file: File) => {
      const tempId = `temp-${Date.now()}-${Math.random()}`;

      // Initialize progress
      setUploads((prev) => {
        const updated = new Map(prev);
        updated.set(tempId, {
          fileId: tempId,
          fileName: file.name,
          progress: 0,
          status: 'pending',
        });
        return updated;
      });

      try {
        // Step 1: Get presigned URL
        const uploadData = await filesApi.getUploadUrl(
          folderId,
          file.name,
          file.type,
          file.size
        );

        updateUploadProgress(tempId, {
          fileId: uploadData.file_id,
          status: 'uploading',
        });

        // Step 2: Upload to S3
        const formData = new FormData();
        Object.entries(uploadData.upload_fields).forEach(([key, value]) => {
          formData.append(key, value);
        });
        formData.append('file', file);

        const xhr = new XMLHttpRequest();

        // Track upload progress
        xhr.upload.addEventListener('progress', (e) => {
          if (e.lengthComputable) {
            const progress = Math.round((e.loaded / e.total) * 100);
            updateUploadProgress(tempId, { progress });
          }
        });

        // Upload promise
        const uploadPromise = new Promise<void>((resolve, reject) => {
          xhr.addEventListener('load', () => {
            if (xhr.status >= 200 && xhr.status < 300) {
              resolve();
            } else {
              reject(new Error(`Upload failed with status ${xhr.status}`));
            }
          });
          xhr.addEventListener('error', () => reject(new Error('Upload failed')));
          xhr.addEventListener('abort', () => reject(new Error('Upload aborted')));
        });

        xhr.open('POST', uploadData.upload_url);
        xhr.send(formData);

        await uploadPromise;

        updateUploadProgress(tempId, {
          progress: 100,
          status: 'processing',
        });

        // Step 3: Confirm upload
        await filesApi.confirmUpload(uploadData.file_id);

        updateUploadProgress(tempId, {
          status: 'complete',
        });

        // Refresh file list
        queryClient.invalidateQueries({ queryKey: ['files', folderId] });

        toast.success(`${file.name} uploaded successfully`);

        return uploadData.file_id;
      } catch (error) {
        const message = error instanceof Error ? error.message : 'Upload failed';
        updateUploadProgress(tempId, {
          status: 'error',
          error: message,
        });
        toast.error(`Failed to upload ${file.name}: ${message}`);
        throw error;
      }
    },
    [folderId, queryClient, updateUploadProgress]
  );

  const uploadMultiple = useCallback(
    async (files: File[]) => {
      const results = await Promise.allSettled(files.map((file) => uploadFile(file)));

      const successful = results.filter((r) => r.status === 'fulfilled').length;
      const failed = results.filter((r) => r.status === 'rejected').length;

      if (failed === 0) {
        toast.success(`All ${successful} files uploaded successfully`);
      } else {
        toast.warning(`${successful} files uploaded, ${failed} failed`);
      }

      return results;
    },
    [uploadFile]
  );

  const clearUpload = useCallback((fileId: string) => {
    setUploads((prev) => {
      const updated = new Map(prev);
      updated.delete(fileId);
      return updated;
    });
  }, []);

  const clearAllUploads = useCallback(() => {
    setUploads(new Map());
  }, []);

  return {
    uploads: Array.from(uploads.values()),
    uploadFile,
    uploadMultiple,
    clearUpload,
    clearAllUploads,
    hasActiveUploads: Array.from(uploads.values()).some(
      (u) => u.status === 'uploading' || u.status === 'pending'
    ),
  };
}
