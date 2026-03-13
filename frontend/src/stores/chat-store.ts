/**
 * Chat State Management with Zustand
 * Manages chat sessions, messages, and streaming state
 */

import { create } from 'zustand';
import { devtools, persist } from 'zustand/middleware';
import { Message, ChatSession, Source, ToolCall } from '@/types/api';

interface ChatStore {
  // Sessions
  sessions: ChatSession[];
  currentSessionId: string | null;
  
  // Messages
  messages: Record<string, Message[]>; // Keyed by sessionId
  
  // UI State
  loading: boolean;
  streaming: boolean;
  error: string | null;
  
  // Actions - Sessions
  setSessions: (sessions: ChatSession[]) => void;
  addSession: (session: ChatSession) => void;
  updateSession: (sessionId: string, updates: Partial<ChatSession>) => void;
  deleteSession: (sessionId: string) => void;
  setCurrentSession: (sessionId: string | null) => void;
  
  // Actions - Messages
  addMessage: (sessionId: string, message: Message) => void;
  updateMessage: (sessionId: string, messageId: string, updates: Partial<Message>) => void;
  deleteMessage: (sessionId: string, messageId: string) => void;
  setMessages: (sessionId: string, messages: Message[]) => void;
  appendToMessage: (sessionId: string, messageId: string, content: string) => void;
  addToolCall: (sessionId: string, messageId: string, toolCall: ToolCall) => void;
  updateToolCall: (sessionId: string, messageId: string, toolCallId: string, updates: Partial<ToolCall>) => void;
  addSources: (sessionId: string, messageId: string, sources: Source[]) => void;
  
  // Actions - UI State
  setLoading: (loading: boolean) => void;
  setStreaming: (streaming: boolean) => void;
  setError: (error: string | null) => void;
  clearError: () => void;
  
  // Utilities
  clearSession: (sessionId: string) => void;
  clearAllSessions: () => void;
}

export const useChatStore = create<ChatStore>()(
  devtools(
    persist(
      (set, get) => ({
        // Initial State
        sessions: [],
        currentSessionId: null,
        messages: {},
        loading: false,
        streaming: false,
        error: null,

        // Session Actions
        setSessions: (sessions) => set({ sessions }),
        
        addSession: (session) => set((state) => ({
          sessions: [session, ...state.sessions],
        })),
        
        updateSession: (sessionId, updates) => set((state) => ({
          sessions: state.sessions.map((s) =>
            s.id === sessionId ? { ...s, ...updates } : s
          ),
        })),
        
        deleteSession: (sessionId) => set((state) => {
          const { [sessionId]: _, ...remainingMessages } = state.messages;
          return {
            sessions: state.sessions.filter((s) => s.id !== sessionId),
            messages: remainingMessages,
            currentSessionId: state.currentSessionId === sessionId ? null : state.currentSessionId,
          };
        }),
        
        setCurrentSession: (sessionId) => set({ currentSessionId: sessionId }),

        // Message Actions
        addMessage: (sessionId, message) => set((state) => ({
          messages: {
            ...state.messages,
            [sessionId]: [...(state.messages[sessionId] || []), message],
          },
        })),
        
        updateMessage: (sessionId, messageId, updates) => set((state) => ({
          messages: {
            ...state.messages,
            [sessionId]: (state.messages[sessionId] || []).map((m) =>
              m.id === messageId ? { ...m, ...updates } : m
            ),
          },
        })),
        
        deleteMessage: (sessionId, messageId) => set((state) => ({
          messages: {
            ...state.messages,
            [sessionId]: (state.messages[sessionId] || []).filter((m) => m.id !== messageId),
          },
        })),
        
        setMessages: (sessionId, messages) => set((state) => ({
          messages: {
            ...state.messages,
            [sessionId]: messages,
          },
        })),
        
        appendToMessage: (sessionId, messageId, content) => set((state) => ({
          messages: {
            ...state.messages,
            [sessionId]: (state.messages[sessionId] || []).map((m) =>
              m.id === messageId
                ? { ...m, content: m.content + content }
                : m
            ),
          },
        })),
        
        addToolCall: (sessionId, messageId, toolCall) => set((state) => ({
          messages: {
            ...state.messages,
            [sessionId]: (state.messages[sessionId] || []).map((m) =>
              m.id === messageId
                ? { ...m, toolCalls: [...(m.toolCalls || []), toolCall] }
                : m
            ),
          },
        })),
        
        updateToolCall: (sessionId, messageId, toolCallId, updates) => set((state) => ({
          messages: {
            ...state.messages,
            [sessionId]: (state.messages[sessionId] || []).map((m) =>
              m.id === messageId
                ? {
                    ...m,
                    toolCalls: (m.toolCalls || []).map((tc) =>
                      tc.id === toolCallId ? { ...tc, ...updates } : tc
                    ),
                  }
                : m
            ),
          },
        })),
        
        addSources: (sessionId, messageId, sources) => set((state) => ({
          messages: {
            ...state.messages,
            [sessionId]: (state.messages[sessionId] || []).map((m) =>
              m.id === messageId
                ? { ...m, sources: [...(m.sources || []), ...sources] }
                : m
            ),
          },
        })),

        // UI State Actions
        setLoading: (loading) => set({ loading }),
        setStreaming: (streaming) => set({ streaming }),
        setError: (error) => set({ error }),
        clearError: () => set({ error: null }),

        // Utilities
        clearSession: (sessionId) => set((state) => ({
          messages: {
            ...state.messages,
            [sessionId]: [],
          },
        })),
        
        clearAllSessions: () => set({
          sessions: [],
          messages: {},
          currentSessionId: null,
        }),
      }),
      {
        name: 'chat-storage',
        partialize: (state) => ({
          sessions: state.sessions,
          currentSessionId: state.currentSessionId,
          // Don't persist messages - load from server
        }),
      }
    ),
    { name: 'ChatStore' }
  )
);
