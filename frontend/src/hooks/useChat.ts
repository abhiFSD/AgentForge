/**
 * Chat Hooks
 * React Query hooks for chat operations
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useState, useCallback } from 'react';
import { chatApi, ChatSession, SendMessageRequest, StreamChunk } from '@/lib/api';
import { queryKeys } from '@/lib/query';
import { toast } from '@/components/ui/Toast';

/**
 * List chat sessions
 */
export function useChatSessions(agentId?: string) {
  return useQuery({
    queryKey: queryKeys.chat.sessions(agentId),
    queryFn: () => chatApi.listSessions(agentId),
  });
}

/**
 * Get single session
 */
export function useChatSession(sessionId: string) {
  return useQuery({
    queryKey: queryKeys.chat.session(sessionId),
    queryFn: () => chatApi.getSession(sessionId),
    enabled: !!sessionId,
  });
}

/**
 * Get messages in session
 */
export function useChatMessages(sessionId: string) {
  return useQuery({
    queryKey: queryKeys.chat.messages(sessionId),
    queryFn: () => chatApi.getMessages(sessionId),
    enabled: !!sessionId,
    refetchOnWindowFocus: false,
  });
}

/**
 * Send message (non-streaming)
 */
export function useSendMessage() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: SendMessageRequest) => chatApi.sendMessage(data),
    onSuccess: (response) => {
      // Invalidate session list and messages
      queryClient.invalidateQueries({ queryKey: queryKeys.chat.sessions() });
      queryClient.invalidateQueries({ queryKey: queryKeys.chat.messages(response.session_id) });
    },
    onError: (error: any) => {
      toast.error('Failed to send message', error.message);
    },
  });
}

/**
 * Send message with streaming
 */
export function useSendMessageStream() {
  const queryClient = useQueryClient();
  const [isStreaming, setIsStreaming] = useState(false);
  const [streamedContent, setStreamedContent] = useState('');
  const [error, setError] = useState<Error | null>(null);

  const sendMessage = useCallback(
    async (data: SendMessageRequest, onChunk?: (chunk: StreamChunk) => void) => {
      setIsStreaming(true);
      setStreamedContent('');
      setError(null);

      try {
        const { sessionId } = await chatApi.sendMessageStream(
          data,
          (chunk) => {
            if (chunk.type === 'token' && chunk.content) {
              setStreamedContent((prev) => prev + chunk.content);
            }
            onChunk?.(chunk);
          },
          (err) => {
            setError(err);
            setIsStreaming(false);
            toast.error('Failed to send message', err.message);
          },
          () => {
            setIsStreaming(false);
            // Invalidate queries after stream completes
            queryClient.invalidateQueries({ queryKey: queryKeys.chat.sessions() });
            queryClient.invalidateQueries({ queryKey: queryKeys.chat.messages(sessionId) });
          }
        );

        return sessionId;
      } catch (err: any) {
        setError(err);
        setIsStreaming(false);
        toast.error('Failed to send message', err.message);
        throw err;
      }
    },
    [queryClient]
  );

  return {
    sendMessage,
    isStreaming,
    streamedContent,
    error,
  };
}

/**
 * Update session title
 */
export function useUpdateSessionTitle() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ sessionId, title }: { sessionId: string; title: string }) =>
      chatApi.updateSessionTitle(sessionId, title),
    onSuccess: (updatedSession) => {
      queryClient.invalidateQueries({ queryKey: queryKeys.chat.sessions() });
      queryClient.invalidateQueries({ queryKey: queryKeys.chat.session(updatedSession.id) });
      toast.success('Session renamed');
    },
    onError: (error: any) => {
      toast.error('Failed to rename session', error.message);
    },
  });
}

/**
 * Delete session
 */
export function useDeleteSession() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (sessionId: string) => chatApi.deleteSession(sessionId),
    onSuccess: (_, deletedId) => {
      queryClient.invalidateQueries({ queryKey: queryKeys.chat.sessions() });
      queryClient.removeQueries({ queryKey: queryKeys.chat.session(deletedId) });
      queryClient.removeQueries({ queryKey: queryKeys.chat.messages(deletedId) });
      toast.success('Chat deleted');
    },
    onError: (error: any) => {
      toast.error('Failed to delete chat', error.message);
    },
  });
}
