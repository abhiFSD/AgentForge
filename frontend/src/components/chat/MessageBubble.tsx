/**
 * Message Bubble Component
 * Displays individual chat messages with rich formatting
 */

'use client';

import React, { useState } from 'react';
import { Message, Agent } from '@/types/api';
import { StreamingText, StaticText } from './StreamingText';
import { SourceCitation } from './SourceCitation';
import { ToolExecutionIndicator } from './ToolExecutionIndicator';
import { Copy, RotateCw, Trash2, User, Bot, Check } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/cjs/styles/prism';

interface MessageBubbleProps {
  message: Message;
  agent?: Agent;
  showAvatar?: boolean;
  showTimestamp?: boolean;
  onRegenerate?: () => void;
  onDelete?: () => void;
  onSourceClick?: (source: any) => void;
  className?: string;
}

export function MessageBubble({
  message,
  agent,
  showAvatar = true,
  showTimestamp = true,
  onRegenerate,
  onDelete,
  onSourceClick,
  className = '',
}: MessageBubbleProps) {
  const [copied, setCopied] = useState(false);
  const isUser = message.role === 'user';
  const isAssistant = message.role === 'assistant';
  const isTool = message.role === 'tool';

  const handleCopy = async () => {
    await navigator.clipboard.writeText(message.content);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div
      className={`flex gap-3 ${isUser ? 'flex-row-reverse' : 'flex-row'} ${className}`}
    >
      {/* Avatar */}
      {showAvatar && (
        <div className="flex-shrink-0">
          {isUser ? (
            <div className="w-8 h-8 rounded-full bg-blue-500 flex items-center justify-center">
              <User className="w-5 h-5 text-white" />
            </div>
          ) : isAssistant && agent ? (
            <div className="w-8 h-8 rounded-full bg-gray-200 flex items-center justify-center text-lg">
              {agent.avatar}
            </div>
          ) : (
            <div className="w-8 h-8 rounded-full bg-gray-700 flex items-center justify-center">
              <Bot className="w-5 h-5 text-white" />
            </div>
          )}
        </div>
      )}

      {/* Message Content */}
      <div className={`flex-1 max-w-3xl ${isUser ? 'items-end' : 'items-start'}`}>
        {/* Message Bubble */}
        <div
          className={`rounded-2xl px-4 py-3 ${
            isUser
              ? 'bg-blue-500 text-white ml-auto'
              : isTool
              ? 'bg-yellow-50 border border-yellow-200 text-gray-900'
              : 'bg-gray-100 text-gray-900'
          } ${isUser ? 'rounded-tr-sm' : 'rounded-tl-sm'}`}
        >
          {/* Tool Execution Indicators */}
          {message.toolCalls && message.toolCalls.length > 0 && (
            <div className="mb-3">
              <ToolExecutionIndicator toolCalls={message.toolCalls} />
            </div>
          )}

          {/* Message Content */}
          <div className="prose prose-sm max-w-none">
            {message.streaming ? (
              <StreamingText text={message.content} />
            ) : isUser ? (
              <StaticText text={message.content} />
            ) : (
              <MessageMarkdown content={message.content} isUser={isUser} />
            )}
          </div>

          {/* Error State */}
          {message.error && (
            <div className="mt-2 p-2 bg-red-100 border border-red-200 rounded text-sm text-red-700">
              Error: {message.error}
            </div>
          )}

          {/* Loading State */}
          {message.status === 'streaming' && !message.content && (
            <div className="flex items-center gap-2 text-gray-500">
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" />
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce [animation-delay:0.2s]" />
              <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce [animation-delay:0.4s]" />
            </div>
          )}
        </div>

        {/* Sources */}
        {message.sources && message.sources.length > 0 && (
          <div className="mt-2">
            <SourceCitation sources={message.sources} onSourceClick={onSourceClick} />
          </div>
        )}

        {/* Metadata */}
        <div className="flex items-center gap-2 mt-1 px-2">
          {showTimestamp && (
            <span className="text-xs text-gray-500">
              {formatTime(message.timestamp)}
            </span>
          )}

          {/* Actions */}
          {!isUser && !message.streaming && (
            <div className="flex items-center gap-1 ml-auto">
              <button
                onClick={handleCopy}
                className="p-1 hover:bg-gray-200 rounded transition-colors"
                title="Copy message"
              >
                {copied ? (
                  <Check className="w-3.5 h-3.5 text-green-600" />
                ) : (
                  <Copy className="w-3.5 h-3.5 text-gray-500" />
                )}
              </button>

              {onRegenerate && (
                <button
                  onClick={onRegenerate}
                  className="p-1 hover:bg-gray-200 rounded transition-colors"
                  title="Regenerate response"
                >
                  <RotateCw className="w-3.5 h-3.5 text-gray-500" />
                </button>
              )}

              {onDelete && (
                <button
                  onClick={onDelete}
                  className="p-1 hover:bg-red-100 rounded transition-colors"
                  title="Delete message"
                >
                  <Trash2 className="w-3.5 h-3.5 text-gray-500 hover:text-red-600" />
                </button>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

/**
 * Markdown Renderer
 */
function MessageMarkdown({ content, isUser }: { content: string; isUser: boolean }) {
  return (
    <ReactMarkdown
      className={`markdown-content ${isUser ? 'text-white' : 'text-gray-900'}`}
      components={{
        code({ node, inline, className, children, ...props }) {
          const match = /language-(\w+)/.exec(className || '');
          const language = match ? match[1] : '';

          return !inline && language ? (
            <div className="my-2 rounded-lg overflow-hidden">
              <div className="bg-gray-800 px-4 py-2 flex items-center justify-between">
                <span className="text-xs text-gray-400 font-mono">{language}</span>
                <button
                  onClick={() => {
                    navigator.clipboard.writeText(String(children));
                  }}
                  className="text-xs text-gray-400 hover:text-white transition-colors"
                >
                  Copy
                </button>
              </div>
              <SyntaxHighlighter
                style={vscDarkPlus}
                language={language}
                PreTag="div"
                className="!my-0 !rounded-t-none"
                {...props}
              >
                {String(children).replace(/\n$/, '')}
              </SyntaxHighlighter>
            </div>
          ) : (
            <code
              className={`px-1.5 py-0.5 rounded text-sm font-mono ${
                isUser ? 'bg-blue-600' : 'bg-gray-200'
              }`}
              {...props}
            >
              {children}
            </code>
          );
        },
        a({ href, children }) {
          return (
            <a
              href={href}
              target="_blank"
              rel="noopener noreferrer"
              className={`underline ${isUser ? 'text-white' : 'text-blue-600'} hover:opacity-80`}
            >
              {children}
            </a>
          );
        },
      }}
    >
      {content}
    </ReactMarkdown>
  );
}

/**
 * Format timestamp
 */
function formatTime(date: Date): string {
  const now = new Date();
  const messageDate = new Date(date);
  const diffMs = now.getTime() - messageDate.getTime();
  const diffMins = Math.floor(diffMs / 60000);

  if (diffMins < 1) return 'Just now';
  if (diffMins < 60) return `${diffMins}m ago`;
  
  const diffHours = Math.floor(diffMins / 60);
  if (diffHours < 24) return `${diffHours}h ago`;

  return messageDate.toLocaleTimeString('en-US', {
    hour: 'numeric',
    minute: '2-digit',
  });
}
