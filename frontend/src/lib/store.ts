import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';

// ============================================
// TYPES
// ============================================

interface User {
  id: string;
  email: string;
  name?: string;
  plan: 'free' | 'starter' | 'pro' | 'team';
  language: string;
  googleId?: string;
}

interface Workspace {
  id: string;
  name: string;
  createdAt: string;
}

interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'tool';
  content: string;
  timestamp: Date;
  toolCalls?: any[];
  sources?: any[];
  streaming?: boolean;
}

interface ChatSession {
  id: string;
  agentId?: string;
  title?: string;
  messages: ChatMessage[];
  createdAt: string;
}

// ============================================
// USER STORE
// ============================================

interface UserState {
  user: User | null;
  setUser: (user: User | null) => void;
  updateUser: (updates: Partial<User>) => void;
}

export const useUserStore = create<UserState>()(
  persist(
    (set) => ({
      user: null,
      setUser: (user) => set({ user }),
      updateUser: (updates) =>
        set((state) => ({
          user: state.user ? { ...state.user, ...updates } : null,
        })),
    }),
    {
      name: 'user-storage',
      storage: createJSONStorage(() => localStorage),
    }
  )
);

// ============================================
// WORKSPACE STORE
// ============================================

interface WorkspaceState {
  currentWorkspace: Workspace | null;
  workspaces: Workspace[];
  setCurrentWorkspace: (workspace: Workspace | null) => void;
  setWorkspaces: (workspaces: Workspace[]) => void;
  addWorkspace: (workspace: Workspace) => void;
  removeWorkspace: (id: string) => void;
}

export const useWorkspaceStore = create<WorkspaceState>()(
  persist(
    (set) => ({
      currentWorkspace: null,
      workspaces: [],
      setCurrentWorkspace: (workspace) => set({ currentWorkspace: workspace }),
      setWorkspaces: (workspaces) => set({ workspaces }),
      addWorkspace: (workspace) =>
        set((state) => ({
          workspaces: [...state.workspaces, workspace],
        })),
      removeWorkspace: (id) =>
        set((state) => ({
          workspaces: state.workspaces.filter((w) => w.id !== id),
          currentWorkspace:
            state.currentWorkspace?.id === id ? null : state.currentWorkspace,
        })),
    }),
    {
      name: 'workspace-storage',
      storage: createJSONStorage(() => localStorage),
    }
  )
);

// ============================================
// CHAT STORE
// ============================================

interface ChatState {
  sessions: Record<string, ChatSession>;
  currentSessionId: string | null;
  setCurrentSession: (sessionId: string | null) => void;
  addSession: (session: ChatSession) => void;
  removeSession: (sessionId: string) => void;
  addMessage: (sessionId: string, message: ChatMessage) => void;
  updateMessage: (sessionId: string, messageId: string, updates: Partial<ChatMessage>) => void;
  clearSession: (sessionId: string) => void;
}

export const useChatStore = create<ChatState>()(
  persist(
    (set) => ({
      sessions: {},
      currentSessionId: null,
      setCurrentSession: (sessionId) => set({ currentSessionId: sessionId }),
      addSession: (session) =>
        set((state) => ({
          sessions: { ...state.sessions, [session.id]: session },
        })),
      removeSession: (sessionId) =>
        set((state) => {
          const { [sessionId]: removed, ...remaining } = state.sessions;
          return {
            sessions: remaining,
            currentSessionId:
              state.currentSessionId === sessionId ? null : state.currentSessionId,
          };
        }),
      addMessage: (sessionId, message) =>
        set((state) => {
          const session = state.sessions[sessionId];
          if (!session) return state;
          return {
            sessions: {
              ...state.sessions,
              [sessionId]: {
                ...session,
                messages: [...session.messages, message],
              },
            },
          };
        }),
      updateMessage: (sessionId, messageId, updates) =>
        set((state) => {
          const session = state.sessions[sessionId];
          if (!session) return state;
          return {
            sessions: {
              ...state.sessions,
              [sessionId]: {
                ...session,
                messages: session.messages.map((msg) =>
                  msg.id === messageId ? { ...msg, ...updates } : msg
                ),
              },
            },
          };
        }),
      clearSession: (sessionId) =>
        set((state) => {
          const session = state.sessions[sessionId];
          if (!session) return state;
          return {
            sessions: {
              ...state.sessions,
              [sessionId]: {
                ...session,
                messages: [],
              },
            },
          };
        }),
    }),
    {
      name: 'chat-storage',
      storage: createJSONStorage(() => localStorage),
      partialize: (state) => ({
        // Don't persist messages, only session metadata
        sessions: Object.fromEntries(
          Object.entries(state.sessions).map(([id, session]) => [
            id,
            { ...session, messages: [] },
          ])
        ),
        currentSessionId: state.currentSessionId,
      }),
    }
  )
);

// ============================================
// UI STORE
// ============================================

interface UIState {
  sidebarCollapsed: boolean;
  theme: 'light' | 'dark' | 'system';
  language: string;
  setSidebarCollapsed: (collapsed: boolean) => void;
  toggleSidebar: () => void;
  setTheme: (theme: 'light' | 'dark' | 'system') => void;
  setLanguage: (language: string) => void;
}

export const useUIStore = create<UIState>()(
  persist(
    (set) => ({
      sidebarCollapsed: false,
      theme: 'system',
      language: 'en',
      setSidebarCollapsed: (collapsed) => set({ sidebarCollapsed: collapsed }),
      toggleSidebar: () => set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),
      setTheme: (theme) => set({ theme }),
      setLanguage: (language) => set({ language }),
    }),
    {
      name: 'ui-storage',
      storage: createJSONStorage(() => localStorage),
    }
  )
);

// ============================================
// FILE UPLOAD STORE
// ============================================

interface FileUpload {
  id: string;
  file: File;
  progress: number;
  status: 'pending' | 'uploading' | 'success' | 'error';
  error?: string;
}

interface FileUploadState {
  uploads: Record<string, FileUpload>;
  addUpload: (upload: FileUpload) => void;
  updateUpload: (id: string, updates: Partial<FileUpload>) => void;
  removeUpload: (id: string) => void;
  clearCompleted: () => void;
}

export const useFileUploadStore = create<FileUploadState>((set) => ({
  uploads: {},
  addUpload: (upload) =>
    set((state) => ({
      uploads: { ...state.uploads, [upload.id]: upload },
    })),
  updateUpload: (id, updates) =>
    set((state) => ({
      uploads: {
        ...state.uploads,
        [id]: { ...state.uploads[id], ...updates },
      },
    })),
  removeUpload: (id) =>
    set((state) => {
      const { [id]: removed, ...remaining } = state.uploads;
      return { uploads: remaining };
    }),
  clearCompleted: () =>
    set((state) => ({
      uploads: Object.fromEntries(
        Object.entries(state.uploads).filter(
          ([_, upload]) => upload.status !== 'success' && upload.status !== 'error'
        )
      ),
    })),
}));
