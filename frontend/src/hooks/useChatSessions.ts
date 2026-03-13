/**
 * Chat Sessions Management Hook
 * Handles loading, creating, and managing chat sessions
 */

import { useState, useEffect, useCallback } from 'react';
import { useChatStore } from '@/stores/chat-store';
import { chatApi } from '@/lib/chat-api';
import { ChatSession } from '@/types/api';

export function useChatSessions() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const {
    sessions,
    setSessions,
    addSession,
    updateSession: updateStoreSession,
    deleteSession: deleteStoreSession,
    setCurrentSession,
    currentSessionId,
  } = useChatStore();

  /**
   * Load all sessions
   */
  const loadSessions = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      const loadedSessions = await chatApi.listSessions();
      setSessions(loadedSessions);
    } catch (err) {
      const errorMsg = err instanceof Error ? err.message : 'Failed to load sessions';
      setError(errorMsg);
    } finally {
      setLoading(false);
    }
  }, [setSessions]);

  /**
   * Create a new session
   */
  const createSession = useCallback(
    async (data: { title?: string; agentId?: string }): Promise<ChatSession> => {
      try {
        setError(null);
        const newSession = await chatApi.createSession(data);
        addSession(newSession);
        setCurrentSession(newSession.id);
        return newSession;
      } catch (err) {
        const errorMsg = err instanceof Error ? err.message : 'Failed to create session';
        setError(errorMsg);
        throw err;
      }
    },
    [addSession, setCurrentSession]
  );

  /**
   * Update a session
   */
  const updateSession = useCallback(
    async (sessionId: string, updates: Partial<ChatSession>) => {
      try {
        setError(null);
        const updatedSession = await chatApi.updateSession(sessionId, updates);
        updateStoreSession(sessionId, updatedSession);
        return updatedSession;
      } catch (err) {
        const errorMsg = err instanceof Error ? err.message : 'Failed to update session';
        setError(errorMsg);
        throw err;
      }
    },
    [updateStoreSession]
  );

  /**
   * Delete a session
   */
  const deleteSession = useCallback(
    async (sessionId: string) => {
      try {
        setError(null);
        await chatApi.deleteSession(sessionId);
        deleteStoreSession(sessionId);
      } catch (err) {
        const errorMsg = err instanceof Error ? err.message : 'Failed to delete session';
        setError(errorMsg);
        throw err;
      }
    },
    [deleteStoreSession]
  );

  /**
   * Rename a session
   */
  const renameSession = useCallback(
    async (sessionId: string, newTitle: string) => {
      return updateSession(sessionId, { title: newTitle });
    },
    [updateSession]
  );

  /**
   * Get a specific session
   */
  const getSession = useCallback(
    (sessionId: string): ChatSession | undefined => {
      return sessions.find((s) => s.id === sessionId);
    },
    [sessions]
  );

  /**
   * Get grouped sessions
   */
  const groupedSessions = useCallback(() => {
    const now = new Date();
    const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    const yesterday = new Date(today);
    yesterday.setDate(yesterday.getDate() - 1);
    const lastWeek = new Date(today);
    lastWeek.setDate(lastWeek.getDate() - 7);

    const groups = {
      today: [] as ChatSession[],
      yesterday: [] as ChatSession[],
      lastWeek: [] as ChatSession[],
      older: [] as ChatSession[],
    };

    sessions.forEach((session) => {
      const sessionDate = new Date(session.lastMessageAt || session.createdAt);
      
      if (sessionDate >= today) {
        groups.today.push(session);
      } else if (sessionDate >= yesterday) {
        groups.yesterday.push(session);
      } else if (sessionDate >= lastWeek) {
        groups.lastWeek.push(session);
      } else {
        groups.older.push(session);
      }
    });

    return groups;
  }, [sessions]);

  /**
   * Load sessions on mount
   */
  useEffect(() => {
    loadSessions();
  }, [loadSessions]);

  return {
    // State
    sessions,
    currentSessionId,
    loading,
    error,

    // Grouped sessions
    groupedSessions: groupedSessions(),

    // Actions
    loadSessions,
    createSession,
    updateSession,
    deleteSession,
    renameSession,
    setCurrentSession,
    getSession,
  };
}
