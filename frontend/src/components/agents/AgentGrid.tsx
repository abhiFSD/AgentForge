/**
 * Agent Grid Component
 * Grid display of agent cards
 */

import { Agent } from '@/lib/agents-api';
import { AgentCard } from './AgentCard';
import { Bot, Loader2 } from 'lucide-react';
import { cn } from '@/lib/utils';

interface AgentGridProps {
  agents: Agent[];
  isLoading?: boolean;
  onAgentClick?: (agentId: string) => void;
  onAgentEdit?: (agentId: string) => void;
  onAgentDelete?: (agentId: string) => void;
  onAgentClone?: (agentId: string) => void;
  onAgentChat?: (agentId: string) => void;
  emptyMessage?: string;
  className?: string;
}

export function AgentGrid({
  agents,
  isLoading,
  onAgentClick,
  onAgentEdit,
  onAgentDelete,
  onAgentClone,
  onAgentChat,
  emptyMessage = 'No agents yet',
  className,
}: AgentGridProps) {
  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-8 h-8 animate-spin text-gray-400" />
      </div>
    );
  }

  if (agents.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-64 text-gray-500">
        <Bot className="w-16 h-16 mb-4 text-gray-300" />
        <p className="text-lg font-medium">{emptyMessage}</p>
        <p className="text-sm">Create your first agent to get started</p>
      </div>
    );
  }

  return (
    <div
      className={cn(
        'grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6',
        className
      )}
    >
      {agents.map((agent) => (
        <AgentCard
          key={agent.id}
          agent={agent}
          onClick={() => onAgentClick?.(agent.id)}
          onEdit={onAgentEdit}
          onDelete={onAgentDelete}
          onClone={onAgentClone}
          onChat={onAgentChat}
        />
      ))}
    </div>
  );
}
