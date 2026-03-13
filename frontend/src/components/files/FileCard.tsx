/**
 * File Card Component
 * Individual file display card with actions
 */

import { useState } from 'react';
import { File as FileType } from '@/lib/files-api';
import { Card } from '@/components/ui/card';
import { VectorizationStatus } from './VectorizationStatus';
import {
  FileText,
  FileType as FileTypeIcon,
  Download,
  Trash2,
  MoreVertical,
  Image as ImageIcon,
  FileSpreadsheet,
} from 'lucide-react';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { Button } from '@/components/ui/button';
import { formatBytes, formatDate } from '@/lib/utils';
import { cn } from '@/lib/utils';

interface FileCardProps {
  file: FileType;
  onClick?: () => void;
  onDelete?: (fileId: string) => void;
  onDownload?: (fileId: string) => void;
  selected?: boolean;
  className?: string;
}

export function FileCard({
  file,
  onClick,
  onDelete,
  onDownload,
  selected,
  className,
}: FileCardProps) {
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  const getFileIcon = () => {
    const type = file.type.toLowerCase();
    if (type.includes('pdf')) return FileText;
    if (type.includes('image')) return ImageIcon;
    if (type.includes('spreadsheet') || type.includes('csv') || type.includes('excel'))
      return FileSpreadsheet;
    return FileTypeIcon;
  };

  const Icon = getFileIcon();

  const handleDelete = (e: React.MouseEvent) => {
    e.stopPropagation();
    if (onDelete && confirm('Are you sure you want to delete this file?')) {
      onDelete(file.id);
    }
  };

  const handleDownload = (e: React.MouseEvent) => {
    e.stopPropagation();
    if (onDownload) {
      onDownload(file.id);
    }
  };

  return (
    <Card
      className={cn(
        'group relative flex flex-col p-4 hover:shadow-md transition-all cursor-pointer',
        selected && 'ring-2 ring-primary ring-offset-2',
        className
      )}
      onClick={onClick}
    >
      {/* File Icon/Thumbnail */}
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center justify-center w-12 h-12 bg-gray-100 rounded-lg">
          {file.thumbnail_url ? (
            <img
              src={file.thumbnail_url}
              alt={file.name}
              className="w-full h-full object-cover rounded-lg"
            />
          ) : (
            <Icon className="w-6 h-6 text-gray-600" />
          )}
        </div>

        {/* Actions Menu */}
        <DropdownMenu open={isMenuOpen} onOpenChange={setIsMenuOpen}>
          <DropdownMenuTrigger asChild onClick={(e) => e.stopPropagation()}>
            <Button
              variant="ghost"
              size="sm"
              className="h-8 w-8 p-0 opacity-0 group-hover:opacity-100 transition-opacity"
            >
              <MoreVertical className="h-4 w-4" />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            <DropdownMenuItem onClick={handleDownload}>
              <Download className="mr-2 h-4 w-4" />
              Download
            </DropdownMenuItem>
            <DropdownMenuItem
              onClick={handleDelete}
              className="text-red-600 focus:text-red-600"
            >
              <Trash2 className="mr-2 h-4 w-4" />
              Delete
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>

      {/* File Name */}
      <h3
        className="text-sm font-medium text-gray-900 line-clamp-2 mb-2"
        title={file.name}
      >
        {file.name}
      </h3>

      {/* File Info */}
      <div className="flex items-center justify-between text-xs text-gray-500 mb-2">
        <span>{formatBytes(file.size)}</span>
        <span>{formatDate(file.created_at)}</span>
      </div>

      {/* Vectorization Status */}
      <VectorizationStatus
        status={file.vector_status}
        error={file.vector_error}
      />
    </Card>
  );
}
