/**
 * Streaming Response Hook
 * Handles Server-Sent Events (SSE) for real-time streaming
 */

import { useState, useCallback, useRef } from 'react';
import { StreamChunk, Message } from '@/types/api';
import { useChatStore } from '@/stores/chat-store';

interface UseStreamingResponseOptions {
  onComplete?: (message: Message) => void;
  onError?: (error: Error) => void;
}

export function useStreamingResponse(options: UseStreamingResponseOptions = {}) {
  const [isStreaming, setIsStreaming] = useState(false);
  const eventSourceRef = useRef<EventSource | null>(null);
  
  const {
    appendToMessage,
    addToolCall,
    updateToolCall,
    addSources,
    updateMessage,
    setStreaming,
  } = useChatStore();

  /**
   * Handle incoming stream chunks
   */
  const handleChunk = useCallback(
    (sessionId: string, messageId: string, chunk: StreamChunk) => {
      switch (chunk.type) {
        case 'start':
          updateMessage(sessionId, messageId, {
            streaming: true,
            status: 'streaming',
          });
          break;

        case 'content':
          if (chunk.content) {
            appendToMessage(sessionId, messageId, chunk.content);
          }
          break;

        case 'tool_call':
          if (chunk.toolCall) {
            // Check if tool call already exists
            const existingToolCall = chunk.toolCall.id;
            if (existingToolCall) {
              updateToolCall(sessionId, messageId, chunk.toolCall.id, chunk.toolCall);
            } else {
              addToolCall(sessionId, messageId, chunk.toolCall);
            }
          }
          break;

        case 'tool_result':
          if (chunk.toolCall) {
            updateToolCall(sessionId, messageId, chunk.toolCall.id, {
              status: 'success',
              result: chunk.toolCall.result,
              completedAt: new Date(),
            });
          }
          break;

        case 'sources':
          if (chunk.sources) {
            addSources(sessionId, messageId, chunk.sources);
          }
          break;

        case 'done':
          updateMessage(sessionId, messageId, {
            streaming: false,
            status: 'sent',
          });
          break;

        case 'error':
          updateMessage(sessionId, messageId, {
            streaming: false,
            status: 'error',
            error: chunk.error || 'An error occurred',
          });
          break;
      }
    },
    [appendToMessage, addToolCall, updateToolCall, addSources, updateMessage]
  );

  /**
   * Start streaming
   */
  const startStreaming = useCallback(
    (
      sessionId: string,
      messageId: string,
      streamUrl: string,
      onChunkCallback?: (chunk: StreamChunk) => void
    ) => {
      // Close any existing connection
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
      }

      setIsStreaming(true);
      setStreaming(true);

      const eventSource = new EventSource(streamUrl);
      eventSourceRef.current = eventSource;

      eventSource.onmessage = (event) => {
        if (event.data === '[DONE]') {
          eventSource.close();
          setIsStreaming(false);
          setStreaming(false);
          return;
        }

        try {
          const chunk: StreamChunk = JSON.parse(event.data);

          // Call custom callback if provided
          if (onChunkCallback) {
            onChunkCallback(chunk);
          }

          // Handle chunk
          handleChunk(sessionId, messageId, chunk);

          // Handle completion
          if (chunk.type === 'done') {
            if (options.onComplete && chunk.metadata?.message) {
              options.onComplete(chunk.metadata.message as Message);
            }
            eventSource.close();
            setIsStreaming(false);
            setStreaming(false);
          }

          // Handle error
          if (chunk.type === 'error') {
            const error = new Error(chunk.error || 'Streaming error');
            if (options.onError) {
              options.onError(error);
            }
            eventSource.close();
            setIsStreaming(false);
            setStreaming(false);
          }
        } catch (error) {
          console.error('Failed to parse SSE chunk:', error);
        }
      };

      eventSource.onerror = (error) => {
        console.error('SSE connection error:', error);
        const err = new Error('Streaming connection failed');
        if (options.onError) {
          options.onError(err);
        }
        eventSource.close();
        setIsStreaming(false);
        setStreaming(false);
      };

      return eventSource;
    },
    [handleChunk, setStreaming, options]
  );

  /**
   * Stop streaming
   */
  const stopStreaming = useCallback(() => {
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
      eventSourceRef.current = null;
    }
    setIsStreaming(false);
    setStreaming(false);
  }, [setStreaming]);

  return {
    isStreaming,
    startStreaming,
    stopStreaming,
  };
}
