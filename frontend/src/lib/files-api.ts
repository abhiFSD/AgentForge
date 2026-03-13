/**
 * File Management API Client
 * Handles all file and folder operations
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface Folder {
  id: string;
  name: string;
  parent_id: string | null;
  workspace_id: string;
  path: string;
  file_count: number;
  created_at: string;
  updated_at: string;
}

export interface File {
  id: string;
  name: string;
  type: string;
  size: number;
  folder_id: string;
  s3_key: string;
  thumbnail_url?: string;
  vector_status: 'pending' | 'processing' | 'ready' | 'error';
  vector_error?: string;
  created_at: string;
  updated_at: string;
}

export interface UploadUrlResponse {
  upload_url: string;
  upload_fields: Record<string, string>;
  file_id: string;
}

export interface FolderTree extends Folder {
  children: FolderTree[];
}

// Folder Operations
export const filesApi = {
  // Get folder tree for workspace
  async getFolders(workspaceId: string): Promise<FolderTree[]> {
    const response = await fetch(`${API_BASE}/api/workspaces/${workspaceId}/folders`, {
      headers: {
        'Authorization': `Bearer ${getAuthToken()}`,
      },
    });
    if (!response.ok) throw new Error('Failed to fetch folders');
    return response.json();
  },

  // Create folder
  async createFolder(workspaceId: string, name: string, parentId?: string): Promise<Folder> {
    const response = await fetch(`${API_BASE}/api/workspaces/${workspaceId}/folders`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${getAuthToken()}`,
      },
      body: JSON.stringify({ name, parent_id: parentId }),
    });
    if (!response.ok) throw new Error('Failed to create folder');
    return response.json();
  },

  // Update folder
  async updateFolder(folderId: string, data: { name?: string; parent_id?: string }): Promise<Folder> {
    const response = await fetch(`${API_BASE}/api/folders/${folderId}`, {
      method: 'PATCH',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${getAuthToken()}`,
      },
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error('Failed to update folder');
    return response.json();
  },

  // Delete folder
  async deleteFolder(folderId: string): Promise<void> {
    const response = await fetch(`${API_BASE}/api/folders/${folderId}`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${getAuthToken()}`,
      },
    });
    if (!response.ok) throw new Error('Failed to delete folder');
  },

  // File Operations

  // Get files in folder
  async getFiles(folderId: string, options?: {
    limit?: number;
    offset?: number;
    sort?: 'name' | 'date' | 'size';
    filter?: string;
  }): Promise<{ files: File[]; total: number }> {
    const params = new URLSearchParams();
    if (options?.limit) params.set('limit', options.limit.toString());
    if (options?.offset) params.set('offset', options.offset.toString());
    if (options?.sort) params.set('sort', options.sort);
    if (options?.filter) params.set('filter', options.filter);

    const response = await fetch(
      `${API_BASE}/api/folders/${folderId}/files?${params}`,
      {
        headers: {
          'Authorization': `Bearer ${getAuthToken()}`,
        },
      }
    );
    if (!response.ok) throw new Error('Failed to fetch files');
    return response.json();
  },

  // Get presigned upload URL
  async getUploadUrl(
    folderId: string,
    fileName: string,
    fileType: string,
    fileSize: number
  ): Promise<UploadUrlResponse> {
    const response = await fetch(`${API_BASE}/api/folders/${folderId}/files/upload-url`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${getAuthToken()}`,
      },
      body: JSON.stringify({
        file_name: fileName,
        file_type: fileType,
        file_size: fileSize,
      }),
    });
    if (!response.ok) throw new Error('Failed to get upload URL');
    return response.json();
  },

  // Confirm upload completed
  async confirmUpload(fileId: string): Promise<File> {
    const response = await fetch(`${API_BASE}/api/files/${fileId}/confirm`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${getAuthToken()}`,
      },
    });
    if (!response.ok) throw new Error('Failed to confirm upload');
    return response.json();
  },

  // Get file details
  async getFile(fileId: string): Promise<File> {
    const response = await fetch(`${API_BASE}/api/files/${fileId}`, {
      headers: {
        'Authorization': `Bearer ${getAuthToken()}`,
      },
    });
    if (!response.ok) throw new Error('Failed to fetch file');
    return response.json();
  },

  // Get download URL
  async getDownloadUrl(fileId: string): Promise<{ download_url: string }> {
    const response = await fetch(`${API_BASE}/api/files/${fileId}/download`, {
      headers: {
        'Authorization': `Bearer ${getAuthToken()}`,
      },
    });
    if (!response.ok) throw new Error('Failed to get download URL');
    return response.json();
  },

  // Delete file
  async deleteFile(fileId: string): Promise<void> {
    const response = await fetch(`${API_BASE}/api/files/${fileId}`, {
      method: 'DELETE',
      headers: {
        'Authorization': `Bearer ${getAuthToken()}`,
      },
    });
    if (!response.ok) throw new Error('Failed to delete file');
  },

  // Get vectorization status
  async getVectorStatus(fileId: string): Promise<{
    status: 'pending' | 'processing' | 'ready' | 'error';
    progress?: number;
    error?: string;
    chunk_count?: number;
  }> {
    const response = await fetch(`${API_BASE}/api/files/${fileId}/vector-status`, {
      headers: {
        'Authorization': `Bearer ${getAuthToken()}`,
      },
    });
    if (!response.ok) throw new Error('Failed to fetch vector status');
    return response.json();
  },
};

// Helper to get auth token (adjust based on your auth solution)
function getAuthToken(): string {
  // If using Clerk, get from session
  // If using local storage, get from there
  return typeof window !== 'undefined' 
    ? localStorage.getItem('auth_token') || ''
    : '';
}
