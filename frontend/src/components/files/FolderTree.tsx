/**
 * Folder Tree Component
 * Hierarchical folder navigation with actions
 */

import { useState } from 'react';
import { FolderTree as FolderTreeType } from '@/lib/files-api';
import {
  Folder,
  FolderOpen,
  ChevronRight,
  ChevronDown,
  Plus,
  Edit,
  Trash2,
  MoreVertical,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { Input } from '@/components/ui/input';
import { cn } from '@/lib/utils';

interface FolderTreeProps {
  folders: FolderTreeType[];
  activeFolderId?: string;
  onSelect: (folderId: string) => void;
  onCreateFolder?: (parentId: string | null, name: string) => void;
  onRenameFolder?: (folderId: string, newName: string) => void;
  onDeleteFolder?: (folderId: string) => void;
  className?: string;
}

export function FolderTree({
  folders,
  activeFolderId,
  onSelect,
  onCreateFolder,
  onRenameFolder,
  onDeleteFolder,
  className,
}: FolderTreeProps) {
  return (
    <div className={cn('space-y-1', className)}>
      {/* Root Level Actions */}
      {onCreateFolder && (
        <Button
          variant="ghost"
          size="sm"
          className="w-full justify-start"
          onClick={() => {
            const name = prompt('Enter folder name:');
            if (name) onCreateFolder(null, name);
          }}
        >
          <Plus className="h-4 w-4 mr-2" />
          New Folder
        </Button>
      )}

      {/* Folder Tree */}
      {folders.map((folder) => (
        <FolderTreeItem
          key={folder.id}
          folder={folder}
          level={0}
          activeFolderId={activeFolderId}
          onSelect={onSelect}
          onCreateFolder={onCreateFolder}
          onRenameFolder={onRenameFolder}
          onDeleteFolder={onDeleteFolder}
        />
      ))}
    </div>
  );
}

interface FolderTreeItemProps {
  folder: FolderTreeType;
  level: number;
  activeFolderId?: string;
  onSelect: (folderId: string) => void;
  onCreateFolder?: (parentId: string, name: string) => void;
  onRenameFolder?: (folderId: string, newName: string) => void;
  onDeleteFolder?: (folderId: string) => void;
}

function FolderTreeItem({
  folder,
  level,
  activeFolderId,
  onSelect,
  onCreateFolder,
  onRenameFolder,
  onDeleteFolder,
}: FolderTreeItemProps) {
  const [isExpanded, setIsExpanded] = useState(true);
  const [isRenaming, setIsRenaming] = useState(false);
  const [renameName, setRenameName] = useState(folder.name);

  const hasChildren = folder.children && folder.children.length > 0;
  const isActive = folder.id === activeFolderId;

  const handleRename = () => {
    if (renameName.trim() && renameName !== folder.name) {
      onRenameFolder?.(folder.id, renameName.trim());
    }
    setIsRenaming(false);
  };

  const handleDelete = () => {
    if (confirm(`Delete folder "${folder.name}"? This will also delete all files inside.`)) {
      onDeleteFolder?.(folder.id);
    }
  };

  const handleCreateSubfolder = () => {
    const name = prompt('Enter folder name:');
    if (name) {
      onCreateFolder?.(folder.id, name);
      setIsExpanded(true);
    }
  };

  return (
    <div>
      {/* Folder Row */}
      <div
        className={cn(
          'group flex items-center gap-1 py-1.5 px-2 rounded-md hover:bg-gray-100 cursor-pointer transition-colors',
          isActive && 'bg-primary/10 hover:bg-primary/15'
        )}
        style={{ paddingLeft: `${level * 16 + 8}px` }}
      >
        {/* Expand/Collapse Button */}
        {hasChildren ? (
          <Button
            variant="ghost"
            size="sm"
            className="h-5 w-5 p-0"
            onClick={(e) => {
              e.stopPropagation();
              setIsExpanded(!isExpanded);
            }}
          >
            {isExpanded ? (
              <ChevronDown className="h-4 w-4" />
            ) : (
              <ChevronRight className="h-4 w-4" />
            )}
          </Button>
        ) : (
          <div className="w-5" />
        )}

        {/* Folder Icon & Name */}
        <div
          className="flex items-center gap-2 flex-1 min-w-0"
          onClick={() => onSelect(folder.id)}
        >
          {isExpanded && hasChildren ? (
            <FolderOpen className="h-4 w-4 text-blue-500 flex-shrink-0" />
          ) : (
            <Folder className="h-4 w-4 text-blue-500 flex-shrink-0" />
          )}

          {isRenaming ? (
            <Input
              value={renameName}
              onChange={(e) => setRenameName(e.target.value)}
              onBlur={handleRename}
              onKeyDown={(e) => {
                if (e.key === 'Enter') handleRename();
                if (e.key === 'Escape') setIsRenaming(false);
              }}
              className="h-6 py-0 px-2 text-sm"
              autoFocus
              onClick={(e) => e.stopPropagation()}
            />
          ) : (
            <span
              className={cn(
                'text-sm truncate',
                isActive ? 'font-medium text-primary' : 'text-gray-700'
              )}
            >
              {folder.name}
            </span>
          )}

          {/* File Count */}
          <span className="text-xs text-gray-400 ml-auto flex-shrink-0">
            {folder.file_count}
          </span>
        </div>

        {/* Actions Menu */}
        <DropdownMenu>
          <DropdownMenuTrigger asChild onClick={(e) => e.stopPropagation()}>
            <Button
              variant="ghost"
              size="sm"
              className="h-6 w-6 p-0 opacity-0 group-hover:opacity-100 transition-opacity"
            >
              <MoreVertical className="h-4 w-4" />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            <DropdownMenuItem onClick={handleCreateSubfolder}>
              <Plus className="mr-2 h-4 w-4" />
              New Subfolder
            </DropdownMenuItem>
            <DropdownMenuItem onClick={() => setIsRenaming(true)}>
              <Edit className="mr-2 h-4 w-4" />
              Rename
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

      {/* Children */}
      {isExpanded && hasChildren && (
        <div>
          {folder.children.map((child) => (
            <FolderTreeItem
              key={child.id}
              folder={child}
              level={level + 1}
              activeFolderId={activeFolderId}
              onSelect={onSelect}
              onCreateFolder={onCreateFolder}
              onRenameFolder={onRenameFolder}
              onDeleteFolder={onDeleteFolder}
            />
          ))}
        </div>
      )}
    </div>
  );
}
