'use client';

import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { folderApi, fileApi } from '@/lib/api';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import {
  Folder,
  FileText,
  Upload,
  Search,
  MoreVertical,
  Download,
  Trash,
} from 'lucide-react';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';

export default function FilesPage() {
  const [searchQuery, setSearchQuery] = useState('');
  const [currentFolderId, setCurrentFolderId] = useState<string | null>(null);

  const { data: folders } = useQuery({
    queryKey: ['folders'],
    queryFn: () => folderApi.list('workspace-id').then((res) => res.data),
  });

  const { data: files } = useQuery({
    queryKey: ['files', currentFolderId],
    queryFn: () =>
      currentFolderId
        ? fileApi.list(currentFolderId).then((res) => res.data)
        : Promise.resolve([]),
    enabled: !!currentFolderId,
  });

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
  };

  const getFileIcon = (type: string) => {
    return <FileText className="h-5 w-5" />;
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Files</h1>
          <p className="text-gray-600">Manage your documents and files</p>
        </div>
        <Button>
          <Upload className="mr-2 h-4 w-4" />
          Upload Files
        </Button>
      </div>

      <div className="relative">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
        <Input
          type="text"
          placeholder="Search files..."
          className="pl-10"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
        />
      </div>

      <div className="grid grid-cols-12 gap-6">
        {/* Folders Sidebar */}
        <Card className="col-span-3 p-4">
          <h3 className="font-semibold mb-4">Folders</h3>
          <div className="space-y-1">
            <div
              className="flex items-center gap-2 px-2 py-1.5 rounded hover:bg-gray-100 cursor-pointer"
              onClick={() => setCurrentFolderId(null)}
            >
              <Folder className="h-4 w-4 text-primary-500" />
              <span className="text-sm">All Files</span>
            </div>
            {folders?.map((folder: any) => (
              <div
                key={folder.id}
                className="flex items-center gap-2 px-2 py-1.5 rounded hover:bg-gray-100 cursor-pointer"
                onClick={() => setCurrentFolderId(folder.id)}
              >
                <Folder className="h-4 w-4 text-primary-500" />
                <span className="text-sm">{folder.name}</span>
              </div>
            ))}
          </div>
        </Card>

        {/* Files Grid */}
        <div className="col-span-9">
          {files && files.length > 0 ? (
            <div className="grid md:grid-cols-3 gap-4">
              {files.map((file: any) => (
                <Card key={file.id} className="p-4 hover:shadow-lg transition-shadow">
                  <div className="flex items-start justify-between mb-2">
                    {getFileIcon(file.file_type)}
                    <DropdownMenu>
                      <DropdownMenuTrigger asChild>
                        <Button variant="ghost" size="icon" className="h-8 w-8">
                          <MoreVertical className="h-4 w-4" />
                        </Button>
                      </DropdownMenuTrigger>
                      <DropdownMenuContent align="end">
                        <DropdownMenuItem>
                          <Download className="mr-2 h-4 w-4" />
                          Download
                        </DropdownMenuItem>
                        <DropdownMenuItem className="text-red-600">
                          <Trash className="mr-2 h-4 w-4" />
                          Delete
                        </DropdownMenuItem>
                      </DropdownMenuContent>
                    </DropdownMenu>
                  </div>
                  <h4 className="font-medium text-sm mb-1 truncate">{file.name}</h4>
                  <div className="flex items-center justify-between text-xs text-gray-600">
                    <span>{formatFileSize(file.size_bytes)}</span>
                    <Badge
                      variant={
                        file.vector_status === 'ready'
                          ? 'default'
                          : file.vector_status === 'processing'
                          ? 'secondary'
                          : 'destructive'
                      }
                      className="text-xs"
                    >
                      {file.vector_status}
                    </Badge>
                  </div>
                </Card>
              ))}
            </div>
          ) : (
            <Card className="p-12 text-center">
              <FileText className="h-16 w-16 mx-auto mb-4 text-gray-400" />
              <h3 className="text-lg font-semibold mb-2">No files yet</h3>
              <p className="text-gray-600 mb-4">
                Upload files to get started with RAG search
              </p>
              <Button>
                <Upload className="mr-2 h-4 w-4" />
                Upload Files
              </Button>
            </Card>
          )}
        </div>
      </div>
    </div>
  );
}
