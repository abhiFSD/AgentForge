/**
 * Chat Container Component
 * Main chat interface that orchestrates all chat functionality
 */

'use client';

import React, { useState, useEffect } from 'react';
import { useChat } from '@/hooks/useChat';
import { MessageList } from './MessageList';
import { ChatInput } from './ChatInput';
import { Agent } from '@/types/api';
import { Settings, MoreVertical, Trash2, Edit } from 'lucide-react';

interface ChatContainerProps {
  sessionId?: string;
  agentId?: string;
  agent?: Agent;
  className?: string;
  onSettingsClick?: () => void;
  onRenameSession?: () => void;
  onDeleteSession?: () => void;
}

export function ChatContainer({
  sessionId: initialSessionId,
  agentId,
  agent,
  className = '',
  onSettingsClick,
  onRenameSession,
  onDeleteSession,
}: ChatContainerProps) {
  const [showOptions, setShowOptions] = useState(false);

  const {
    sessionId,
    messages,
    sending,
    isStreaming,
    error,
    sendMessage,
    regenerate,
    deleteMessage,
    loadMessages,
    clearError,
  } = useChat({
    sessionId: initialSessionId,
    agentId,
    autoLoadMessages: true,
  });

  /**
   * Handle send message
   */
  const handleSend = async (content: string, attachments?: any[]) => {
    await sendMessage(content, attachments);
  };

  /**
   * Handle regenerate
   */
  const handleRegenerate = async (messageId: string) => {
    await regenerate(messageId);
  };

  /**
   * Handle delete message
   */
  const handleDeleteMessage = async (messageId: string) => {
    if (confirm('Are you sure you want to delete this message?')) {
      await deleteMessage(messageId);
    }
  };

  /**
   * Handle source click
   */
  const handleSourceClick = (source: any) => {
    console.log('Source clicked:', source);
    // Open file preview modal or navigate to file
  };

  return (
    <div className={`flex flex-col h-full bg-white ${className}`}>
      {/* Header */}
      <ChatHeader
        agent={agent}
        sessionId={sessionId}
        showOptions={showOptions}
        onToggleOptions={() => setShowOptions(!showOptions)}
        onSettingsClick={onSettingsClick}
        onRenameSession={onRenameSession}
        onDeleteSession={onDeleteSession}
      />

      {/* Error Banner */}
      {error && (
        <div className="px-4 py-3 bg-red-50 border-b border-red-200 flex items-center justify-between">
          <div className="flex-1 text-sm text-red-700">{error}</div>
          <button
            onClick={clearError}
            className="text-red-500 hover:text-red-700 text-sm font-medium"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Messages */}
      <MessageList
        messages={messages}
        agent={agent}
        loading={false}
        onRegenerate={handleRegenerate}
        onDeleteMessage={handleDeleteMessage}
        onSourceClick={handleSourceClick}
        className="flex-1"
      />

      {/* Input */}
      <ChatInput
        onSend={handleSend}
        disabled={isStreaming}
        loading={sending || isStreaming}
        placeholder={
          agent
            ? `Message ${agent.name}...`
            : 'Type your message...'
        }
        allowFileUpload={true}
        maxFiles={5}
      />
    </div>
  );
}

/**
 * Chat Header Component
 */
interface ChatHeaderProps {
  agent?: Agent;
  sessionId: string | null;
  showOptions: boolean;
  onToggleOptions: () => void;
  onSettingsClick?: () => void;
  onRenameSession?: () => void;
  onDeleteSession?: () => void;
}

function ChatHeader({
  agent,
  sessionId,
  showOptions,
  onToggleOptions,
  onSettingsClick,
  onRenameSession,
  onDeleteSession,
}: ChatHeaderProps) {
  return (
    <div className="flex items-center justify-between px-4 py-3 border-b border-gray-200 bg-white">
      {/* Agent Info */}
      <div className="flex items-center gap-3">
        {agent ? (
          <>
            <div className="text-3xl">{agent.avatar}</div>
            <div>
              <h2 className="font-semibold text-gray-900">{agent.name}</h2>
              {agent.description && (
                <p className="text-sm text-gray-500 line-clamp-1">
                  {agent.description}
                </p>
              )}
            </div>
          </>
        ) : (
          <div>
            <h2 className="font-semibold text-gray-900">General Chat</h2>
            <p className="text-sm text-gray-500">Ask me anything</p>
          </div>
        )}
      </div>

      {/* Actions */}
      <div className="flex items-center gap-2">
        {onSettingsClick && (
          <button
            onClick={onSettingsClick}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
            title="Settings"
          >
            <Settings className="w-5 h-5 text-gray-600" />
          </button>
        )}

        {sessionId && (
          <div className="relative">
            <button
              onClick={onToggleOptions}
              className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
              title="More options"
            >
              <MoreVertical className="w-5 h-5 text-gray-600" />
            </button>

            {/* Dropdown Menu */}
            {showOptions && (
              <div className="absolute right-0 mt-2 w-48 bg-white border border-gray-200 rounded-lg shadow-lg z-10">
                {onRenameSession && (
                  <button
                    onClick={() => {
                      onRenameSession();
                      onToggleOptions();
                    }}
                    className="w-full px-4 py-2 text-left text-sm text-gray-700 hover:bg-gray-100 flex items-center gap-2"
                  >
                    <Edit className="w-4 h-4" />
                    Rename chat
                  </button>
                )}

                {onDeleteSession && (
                  <button
                    onClick={() => {
                      if (confirm('Are you sure you want to delete this chat?')) {
                        onDeleteSession();
                      }
                      onToggleOptions();
                    }}
                    className="w-full px-4 py-2 text-left text-sm text-red-600 hover:bg-red-50 flex items-center gap-2"
                  >
                    <Trash2 className="w-4 h-4" />
                    Delete chat
                  </button>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

/**
 * Chat Loading Skeleton
 */
export function ChatSkeleton() {
  return (
    <div className="flex flex-col h-full bg-white animate-pulse">
      {/* Header Skeleton */}
      <div className="flex items-center gap-3 px-4 py-3 border-b border-gray-200">
        <div className="w-10 h-10 bg-gray-200 rounded-full" />
        <div className="flex-1">
          <div className="h-5 bg-gray-200 rounded w-32 mb-2" />
          <div className="h-3 bg-gray-200 rounded w-48" />
        </div>
      </div>

      {/* Messages Skeleton */}
      <div className="flex-1 px-4 py-6 space-y-6">
        {[1, 2, 3].map((i) => (
          <div key={i} className="flex gap-3">
            <div className="w-8 h-8 bg-gray-200 rounded-full" />
            <div className="flex-1">
              <div className="h-4 bg-gray-200 rounded w-3/4 mb-2" />
              <div className="h-4 bg-gray-200 rounded w-1/2" />
            </div>
          </div>
        ))}
      </div>

      {/* Input Skeleton */}
      <div className="px-4 py-3 border-t border-gray-200">
        <div className="h-12 bg-gray-200 rounded-lg" />
      </div>
    </div>
  );
}
