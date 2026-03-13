/**
 * Tool Execution Indicator Component
 * Shows when tools are being executed during chat
 */

'use client';

import React from 'react';
import { ToolCall } from '@/types/api';
import { Loader2, CheckCircle, XCircle, Wrench } from 'lucide-react';

interface ToolExecutionIndicatorProps {
  toolCalls: ToolCall[];
  className?: string;
}

export function ToolExecutionIndicator({
  toolCalls,
  className = '',
}: ToolExecutionIndicatorProps) {
  if (!toolCalls || toolCalls.length === 0) {
    return null;
  }

  return (
    <div className={`space-y-2 ${className}`}>
      {toolCalls.map((tool) => (
        <ToolCallItem key={tool.id} tool={tool} />
      ))}
    </div>
  );
}

function ToolCallItem({ tool }: { tool: ToolCall }) {
  const getIcon = () => {
    switch (tool.status) {
      case 'running':
        return <Loader2 className="w-4 h-4 animate-spin text-blue-500" />;
      case 'success':
        return <CheckCircle className="w-4 h-4 text-green-500" />;
      case 'error':
        return <XCircle className="w-4 h-4 text-red-500" />;
      default:
        return <Wrench className="w-4 h-4 text-gray-500" />;
    }
  };

  const getStatusText = () => {
    switch (tool.status) {
      case 'running':
        return 'Running...';
      case 'success':
        return 'Complete';
      case 'error':
        return 'Failed';
      default:
        return '';
    }
  };

  const getBgColor = () => {
    switch (tool.status) {
      case 'running':
        return 'bg-blue-50 border-blue-200';
      case 'success':
        return 'bg-green-50 border-green-200';
      case 'error':
        return 'bg-red-50 border-red-200';
      default:
        return 'bg-gray-50 border-gray-200';
    }
  };

  return (
    <div
      className={`flex items-start gap-3 px-3 py-2 rounded-lg border ${getBgColor()} transition-all`}
    >
      <div className="flex-shrink-0 mt-0.5">{getIcon()}</div>
      
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2">
          <span className="text-sm font-medium text-gray-900">
            {formatToolName(tool.name)}
          </span>
          <span className="text-xs text-gray-500">{getStatusText()}</span>
        </div>

        {tool.arguments && tool.status === 'running' && (
          <div className="mt-1 text-xs text-gray-600">
            {formatArguments(tool.arguments)}
          </div>
        )}

        {tool.result && tool.status === 'success' && (
          <div className="mt-1 text-xs text-gray-700 font-mono bg-white px-2 py-1 rounded border border-gray-200">
            {truncate(tool.result, 150)}
          </div>
        )}

        {tool.error && tool.status === 'error' && (
          <div className="mt-1 text-xs text-red-700">
            {tool.error}
          </div>
        )}
      </div>
    </div>
  );
}

/**
 * Format tool name for display
 */
function formatToolName(name: string): string {
  return name
    .replace(/_/g, ' ')
    .replace(/\b\w/g, (char) => char.toUpperCase());
}

/**
 * Format tool arguments for display
 */
function formatArguments(args: Record<string, any>): string {
  const entries = Object.entries(args).slice(0, 2); // Show max 2 arguments
  return entries
    .map(([key, value]) => {
      const formattedKey = key.replace(/_/g, ' ');
      const formattedValue =
        typeof value === 'string' ? truncate(value, 50) : JSON.stringify(value);
      return `${formattedKey}: ${formattedValue}`;
    })
    .join(', ');
}

/**
 * Truncate text
 */
function truncate(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text;
  return text.slice(0, maxLength) + '...';
}
