/**
 * Agent Card Component
 * Display card for user agents
 */

import { Agent } from '@/lib/agents-api';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { Badge } from '@/components/ui/badge';
import {
  MoreVertical,
  MessageSquare,
  Edit,
  Copy,
  Trash2,
  Clock,
} from 'lucide-react';
import { formatDate, cn } from '@/lib/utils';

interface AgentCardProps {
  agent: Agent;
  onClick?: () => void;
  onEdit?: (agentId: string) => void;
  onDelete?: (agentId: string) => void;
  onClone?: (agentId: string) => void;
  onChat?: (agentId: string) => void;
  className?: string;
}

export function AgentCard({
  agent,
  onClick,
  onEdit,
  onDelete,
  onClone,
  onChat,
  className,
}: AgentCardProps) {
  const handleDelete = (e: React.MouseEvent) => {
    e.stopPropagation();
    if (confirm(`Delete agent "${agent.name}"? This action cannot be undone.`)) {
      onDelete?.(agent.id);
    }
  };

  return (
    <Card
      className={cn(
        'group relative flex flex-col p-6 hover:shadow-lg transition-all cursor-pointer',
        className
      )}
      onClick={onClick}
      style={{ borderTopColor: agent.color || undefined, borderTopWidth: 3 }}
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center gap-3 flex-1 min-w-0">
          {/* Avatar */}
          <div
            className="w-12 h-12 rounded-full flex items-center justify-center text-2xl flex-shrink-0"
            style={{ backgroundColor: agent.color ? `${agent.color}20` : '#f3f4f6' }}
          >
            {agent.avatar}
          </div>

          {/* Name & Description */}
          <div className="flex-1 min-w-0">
            <h3 className="text-lg font-semibold text-gray-900 truncate">
              {agent.name}
            </h3>
            {agent.description && (
              <p className="text-sm text-gray-500 line-clamp-2 mt-1">
                {agent.description}
              </p>
            )}
          </div>
        </div>

        {/* Actions Menu */}
        <DropdownMenu>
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
            {onChat && (
              <DropdownMenuItem onClick={() => onChat(agent.id)}>
                <MessageSquare className="mr-2 h-4 w-4" />
                Chat
              </DropdownMenuItem>
            )}
            {onEdit && (
              <DropdownMenuItem onClick={() => onEdit(agent.id)}>
                <Edit className="mr-2 h-4 w-4" />
                Edit
              </DropdownMenuItem>
            )}
            {onClone && (
              <DropdownMenuItem onClick={() => onClone(agent.id)}>
                <Copy className="mr-2 h-4 w-4" />
                Clone
              </DropdownMenuItem>
            )}
            {onDelete && (
              <DropdownMenuItem
                onClick={handleDelete}
                className="text-red-600 focus:text-red-600"
              >
                <Trash2 className="mr-2 h-4 w-4" />
                Delete
              </DropdownMenuItem>
            )}
          </DropdownMenuContent>
        </DropdownMenu>
      </div>

      {/* Badges */}
      <div className="flex flex-wrap gap-2 mb-4">
        <Badge variant="secondary" className="text-xs">
          {agent.language === 'en'
            ? 'English'
            : agent.language === 'hi'
            ? 'हिंदी'
            : 'Auto'}
        </Badge>
        {agent.is_template && (
          <Badge variant="default" className="text-xs">
            Template
          </Badge>
        )}
        {agent.is_public && (
          <Badge variant="outline" className="text-xs">
            Public
          </Badge>
        )}
        {agent.tools.length > 0 && (
          <Badge variant="secondary" className="text-xs">
            {agent.tools.length} {agent.tools.length === 1 ? 'tool' : 'tools'}
          </Badge>
        )}
      </div>

      {/* Stats */}
      <div className="flex items-center justify-between text-sm text-gray-500 pt-4 border-t">
        <div className="flex items-center gap-1">
          <MessageSquare className="h-4 w-4" />
          <span>{agent.message_count} messages</span>
        </div>
        {agent.last_used && (
          <div className="flex items-center gap-1">
            <Clock className="h-4 w-4" />
            <span>{formatDate(agent.last_used)}</span>
          </div>
        )}
      </div>
    </Card>
  );
}
