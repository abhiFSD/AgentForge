/**
 * File API
 * All file-related endpoints including uploads
 */

import apiClient from './client';

export interface File {
  id: string;
  name: string;
  file_type: string;
  file_size: number;
  folder_id: string;
  s3_key: string;
  vector_status: 'pending' | 'processing' | 'ready' | 'error';
  chunk_count: number;
  metadata: Record<string, any>;
  created_at: string;
  updated_at: string;
}

export interface FileUploadResponse {
  file: File;
  upload_url?: string; // For direct S3 upload
}

export const fileApi = {
  /**
   * List files in folder
   */
  list: async (folderId: string): Promise<File[]> => {
    const response = await apiClient.get('/api/v1/files', {
      params: { folder_id: folderId },
    });
    return response.data;
  },

  /**
   * Get file by ID
   */
  get: async (id: string): Promise<File> => {
    const response = await apiClient.get(`/api/v1/files/${id}`);
    return response.data;
  },

  /**
   * Upload file
   * Two-step process: 1) Get presigned URL, 2) Upload to S3
   */
  upload: async (
    folderId: string,
    file: globalThis.File,
    onProgress?: (progress: number) => void
  ): Promise<File> => {
    // Step 1: Request upload URL
    const initResponse = await apiClient.post('/api/v1/files/upload/init', {
      folder_id: folderId,
      file_name: file.name,
      file_type: file.type,
      file_size: file.size,
    });

    const { upload_url, file: fileRecord } = initResponse.data;

    // Step 2: Upload to S3 (or directly to backend if no presigned URL)
    if (upload_url) {
      // Direct S3 upload
      await apiClient.put(upload_url, file, {
        headers: {
          'Content-Type': file.type,
        },
        onUploadProgress: (progressEvent) => {
          if (onProgress && progressEvent.total) {
            const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
            onProgress(percent);
          }
        },
      });

      // Step 3: Confirm upload
      await apiClient.post(`/api/v1/files/${fileRecord.id}/upload/complete`);
    } else {
      // Direct backend upload with FormData
      const formData = new FormData();
      formData.append('file', file);
      formData.append('folder_id', folderId);

      const response = await apiClient.post('/api/v1/files/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          if (onProgress && progressEvent.total) {
            const percent = Math.round((progressEvent.loaded * 100) / progressEvent.total);
            onProgress(percent);
          }
        },
      });

      return response.data;
    }

    return fileRecord;
  },

  /**
   * Delete file
   */
  delete: async (id: string): Promise<void> => {
    await apiClient.delete(`/api/v1/files/${id}`);
  },

  /**
   * Download file
   */
  getDownloadUrl: async (id: string): Promise<string> => {
    const response = await apiClient.get(`/api/v1/files/${id}/download`);
    return response.data.download_url;
  },

  /**
   * Get file vector status
   */
  getVectorStatus: async (id: string): Promise<File['vector_status']> => {
    const response = await apiClient.get(`/api/v1/files/${id}/vector-status`);
    return response.data.status;
  },

  /**
   * Trigger re-vectorization
   */
  revectorize: async (id: string): Promise<void> => {
    await apiClient.post(`/api/v1/files/${id}/revectorize`);
  },
};
