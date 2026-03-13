/**
 * Message List Component
 * Scrollable message list with auto-scroll and infinite loading
 */

'use client';

import React, { useEffect, useRef, useState } from 'react';
import { Message, Agent } from '@/types/api';
import { MessageBubble } from './MessageBubble';
import { Loader2 } from 'lucide-react';

interface MessageListProps {
  messages: Message[];
  agent?: Agent;
  loading?: boolean;
  onLoadMore?: () => void;
  onRegenerate?: (messageId: string) => void;
  onDeleteMessage?: (messageId: string) => void;
  onSourceClick?: (source: any) => void;
  className?: string;
}

export function MessageList({
  messages,
  agent,
  loading = false,
  onLoadMore,
  onRegenerate,
  onDeleteMessage,
  onSourceClick,
  className = '',
}: MessageListProps) {
  const scrollContainerRef = useRef<HTMLDivElement>(null);
  const bottomRef = useRef<HTMLDivElement>(null);
  const [shouldAutoScroll, setShouldAutoScroll] = useState(true);
  const [isNearBottom, setIsNearBottom] = useState(true);

  /**
   * Check if user is near bottom
   */
  const checkIfNearBottom = () => {
    const container = scrollContainerRef.current;
    if (!container) return false;

    const threshold = 100; // pixels from bottom
    const position = container.scrollHeight - container.scrollTop - container.clientHeight;
    return position < threshold;
  };

  /**
   * Handle scroll
   */
  const handleScroll = () => {
    const nearBottom = checkIfNearBottom();
    setIsNearBottom(nearBottom);
    setShouldAutoScroll(nearBottom);

    // Check if we're near the top and should load more
    const container = scrollContainerRef.current;
    if (container && container.scrollTop < 100 && onLoadMore) {
      onLoadMore();
    }
  };

  /**
   * Scroll to bottom
   */
  const scrollToBottom = (behavior: ScrollBehavior = 'smooth') => {
    bottomRef.current?.scrollIntoView({ behavior, block: 'end' });
  };

  /**
   * Auto-scroll when new messages arrive
   */
  useEffect(() => {
    if (shouldAutoScroll) {
      scrollToBottom('smooth');
    }
  }, [messages, shouldAutoScroll]);

  /**
   * Initial scroll to bottom
   */
  useEffect(() => {
    scrollToBottom('auto');
  }, []);

  /**
   * Empty state
   */
  if (messages.length === 0 && !loading) {
    return (
      <div className={`flex-1 flex items-center justify-center ${className}`}>
        <EmptyState agent={agent} />
      </div>
    );
  }

  return (
    <div className="relative flex-1 flex flex-col">
      {/* Scroll Container */}
      <div
        ref={scrollContainerRef}
        onScroll={handleScroll}
        className={`flex-1 overflow-y-auto px-4 py-6 ${className}`}
      >
        {/* Loading Indicator (Top) */}
        {loading && messages.length > 0 && (
          <div className="flex justify-center mb-4">
            <Loader2 className="w-5 h-5 text-gray-400 animate-spin" />
          </div>
        )}

        {/* Messages */}
        <div className="space-y-6 max-w-4xl mx-auto">
          {messages.map((message, index) => {
            const isLastMessage = index === messages.length - 1;
            const canRegenerate = isLastMessage && message.role === 'assistant';

            return (
              <MessageBubble
                key={message.id}
                message={message}
                agent={agent}
                showAvatar={true}
                showTimestamp={true}
                onRegenerate={canRegenerate && onRegenerate ? () => onRegenerate(message.id) : undefined}
                onDelete={onDeleteMessage ? () => onDeleteMessage(message.id) : undefined}
                onSourceClick={onSourceClick}
              />
            );
          })}

          {/* Loading Indicator (New Message) */}
          {loading && messages.length === 0 && (
            <div className="flex justify-center">
              <Loader2 className="w-6 h-6 text-gray-400 animate-spin" />
            </div>
          )}
        </div>

        {/* Bottom Anchor */}
        <div ref={bottomRef} />
      </div>

      {/* Scroll to Bottom Button */}
      {!isNearBottom && (
        <button
          onClick={() => scrollToBottom('smooth')}
          className="absolute bottom-6 right-6 p-3 bg-white border border-gray-300 rounded-full shadow-lg hover:bg-gray-50 transition-all"
          title="Scroll to bottom"
        >
          <svg
            className="w-5 h-5 text-gray-600"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M19 14l-7 7m0 0l-7-7m7 7V3"
            />
          </svg>
        </button>
      )}
    </div>
  );
}

/**
 * Empty State
 */
function EmptyState({ agent }: { agent?: Agent }) {
  return (
    <div className="text-center max-w-md mx-auto px-4">
      {agent ? (
        <>
          <div className="text-6xl mb-4">{agent.avatar}</div>
          <h3 className="text-xl font-semibold text-gray-900 mb-2">
            Chat with {agent.name}
          </h3>
          {agent.description && (
            <p className="text-gray-600 mb-6">{agent.description}</p>
          )}
        </>
      ) : (
        <>
          <div className="w-16 h-16 mx-auto mb-4 bg-gradient-to-br from-blue-500 to-purple-600 rounded-2xl flex items-center justify-center">
            <svg
              className="w-8 h-8 text-white"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z"
              />
            </svg>
          </div>
          <h3 className="text-xl font-semibold text-gray-900 mb-2">
            Start a Conversation
          </h3>
          <p className="text-gray-600 mb-6">
            Send a message to begin chatting
          </p>
        </>
      )}

      {agent && agent.systemPrompt && (
        <div className="mt-6 p-4 bg-gray-50 rounded-lg text-left">
          <div className="text-sm font-medium text-gray-700 mb-2">Capabilities:</div>
          <p className="text-sm text-gray-600 leading-relaxed">
            {agent.systemPrompt.slice(0, 200)}
            {agent.systemPrompt.length > 200 ? '...' : ''}
          </p>
        </div>
      )}

      <div className="mt-8 grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
        <SuggestionCard
          icon="💬"
          title="Ask questions"
          description="Get answers from your documents"
        />
        <SuggestionCard
          icon="📊"
          title="Analyze data"
          description="Extract insights from files"
        />
        <SuggestionCard
          icon="✍️"
          title="Write content"
          description="Generate reports and summaries"
        />
        <SuggestionCard
          icon="🔍"
          title="Search & find"
          description="Query your knowledge base"
        />
      </div>
    </div>
  );
}

/**
 * Suggestion Card
 */
function SuggestionCard({
  icon,
  title,
  description,
}: {
  icon: string;
  title: string;
  description: string;
}) {
  return (
    <div className="p-3 bg-white border border-gray-200 rounded-lg hover:border-blue-300 transition-colors">
      <div className="text-2xl mb-1">{icon}</div>
      <div className="font-medium text-gray-900">{title}</div>
      <div className="text-xs text-gray-500">{description}</div>
    </div>
  );
}
