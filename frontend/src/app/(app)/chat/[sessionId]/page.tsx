/**
 * Chat Session Page
 * Continue existing chat session
 */

'use client';

import React, { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { ChatContainer, ChatSkeleton } from '@/components/chat/ChatContainer';
import { useChatSessions } from '@/hooks/useChatSessions';
import { ArrowLeft, Loader2 } from 'lucide-react';

export default function ChatSessionPage() {
  const params = useParams();
  const router = useRouter();
  const sessionId = params.sessionId as string;

  const {
    getSession,
    updateSession,
    deleteSession,
    loading,
  } = useChatSessions();

  const [session, setSession] = useState(getSession(sessionId));

  useEffect(() => {
    const foundSession = getSession(sessionId);
    if (foundSession) {
      setSession(foundSession);
    }
  }, [sessionId, getSession]);

  const handleRenameSession = async () => {
    const currentTitle = session?.title || 'Untitled Chat';
    const newTitle = prompt('Enter new chat title:', currentTitle);
    
    if (newTitle && newTitle !== currentTitle) {
      try {
        await updateSession(sessionId, { title: newTitle });
        setSession(getSession(sessionId));
      } catch (error) {
        console.error('Failed to rename session:', error);
        alert('Failed to rename chat. Please try again.');
      }
    }
  };

  const handleDeleteSession = async () => {
    if (!confirm('Are you sure you want to delete this chat? This cannot be undone.')) {
      return;
    }

    try {
      await deleteSession(sessionId);
      router.push('/chat');
    } catch (error) {
      console.error('Failed to delete session:', error);
      alert('Failed to delete chat. Please try again.');
    }
  };

  const handleBack = () => {
    router.push('/chat');
  };

  if (loading) {
    return <ChatSkeleton />;
  }

  if (!session) {
    return (
      <div className="flex flex-col items-center justify-center h-screen">
        <div className="text-center">
          <div className="w-16 h-16 mx-auto mb-4 bg-gray-100 rounded-full flex items-center justify-center">
            <Loader2 className="w-8 h-8 text-gray-400 animate-spin" />
          </div>
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            Loading chat...
          </h2>
          <p className="text-gray-500 mb-6">
            Please wait while we load your conversation
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-screen">
      {/* Page Header */}
      <div className="flex items-center gap-3 px-6 py-4 border-b border-gray-200 bg-white">
        <button
          onClick={handleBack}
          className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          title="Back to chats"
        >
          <ArrowLeft className="w-5 h-5 text-gray-600" />
        </button>
        
        <div className="flex-1 min-w-0">
          <h1 className="text-xl font-semibold text-gray-900 truncate">
            {session.title}
          </h1>
          <p className="text-sm text-gray-500">
            {session.messageCount} {session.messageCount === 1 ? 'message' : 'messages'}
            {session.lastMessageAt && (
              <span className="mx-2">•</span>
            )}
            {session.lastMessageAt && formatDate(session.lastMessageAt)}
          </p>
        </div>
      </div>

      {/* Chat Container */}
      <div className="flex-1 overflow-hidden">
        <ChatContainer
          sessionId={sessionId}
          onRenameSession={handleRenameSession}
          onDeleteSession={handleDeleteSession}
        />
      </div>
    </div>
  );
}

/**
 * Format date for display
 */
function formatDate(date: Date): string {
  const now = new Date();
  const messageDate = new Date(date);
  const diffMs = now.getTime() - messageDate.getTime();
  const diffDays = Math.floor(diffMs / (1000 * 60 * 60 * 24));

  if (diffDays === 0) return 'Today';
  if (diffDays === 1) return 'Yesterday';
  if (diffDays < 7) return `${diffDays} days ago`;

  return messageDate.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: messageDate.getFullYear() !== now.getFullYear() ? 'numeric' : undefined,
  });
}
