'use client';

import React, { createContext, useContext, useEffect, useState, useCallback } from 'react';

// Type-only import to avoid SSR issues
import type { AuthUser } from './cognito';

interface AuthContextType {
  user: AuthUser | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  accessToken?: string;
  signIn: (email: string, password: string) => Promise<{ success: boolean; error?: string }>;
  signUp: (email: string, password: string, name?: string) => Promise<{ success: boolean; error?: string; needsConfirmation?: boolean }>;
  confirmSignUp: (email: string, code: string) => Promise<{ success: boolean; error?: string }>;
  signOut: () => Promise<void>;
  forgotPassword: (email: string) => Promise<{ success: boolean; error?: string }>;
  confirmForgotPassword: (email: string, code: string, newPassword: string) => Promise<{ success: boolean; error?: string }>;
  refreshSession: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [accessToken, setAccessToken] = useState<string | undefined>();
  const [mounted, setMounted] = useState(false);

  const refreshSession = useCallback(async () => {
    if (typeof window === 'undefined') return;
    
    try {
      const { getAuthSession } = await import('./cognito');
      const session = await getAuthSession();
      setUser(session.user);
      setAccessToken(session.accessToken);
      // Store token in localStorage for API calls
      if (session.accessToken) {
        localStorage.setItem('auth_token', session.accessToken);
      }
    } catch (error) {
      setUser(null);
      setAccessToken(undefined);
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    setMounted(true);
    
    // Initialize auth on mount
    const initAuth = async () => {
      await refreshSession();
      
      // Set up Hub listener for auth events
      try {
        const { Hub } = await import('aws-amplify/utils');
        const unsubscribe = Hub.listen('auth', ({ payload }) => {
          switch (payload.event) {
            case 'signedIn':
              refreshSession();
              break;
            case 'signedOut':
              setUser(null);
              setAccessToken(undefined);
              break;
            case 'tokenRefresh':
              refreshSession();
              break;
          }
        });
        
        return () => unsubscribe();
      } catch (e) {
        console.warn('Hub listener setup failed:', e);
      }
    };
    
    initAuth();
  }, [refreshSession]);

  const handleSignIn = useCallback(async (email: string, password: string) => {
    try {
      const { signIn } = await import('./cognito');
      const result = await signIn(email, password);
      if (result.success && result.result?.isSignedIn) {
        await new Promise(resolve => setTimeout(resolve, 300));
        await refreshSession();
      }
      return result;
    } catch (error: any) {
      console.error('handleSignIn error:', error);
      return { success: false, error: error.message || 'Sign in failed' };
    }
  }, [refreshSession]);

  const handleSignUp = useCallback(async (email: string, password: string, name?: string) => {
    const { signUp } = await import('./cognito');
    return signUp(email, password, name);
  }, []);

  const handleConfirmSignUp = useCallback(async (email: string, code: string) => {
    const { confirmSignUp } = await import('./cognito');
    return confirmSignUp(email, code);
  }, []);

  const handleSignOut = useCallback(async () => {
    const { signOut } = await import('./cognito');
    await signOut();
    setUser(null);
    setAccessToken(undefined);
    // Clear token from localStorage
    localStorage.removeItem('auth_token');
  }, []);

  const handleForgotPassword = useCallback(async (email: string) => {
    const { forgotPassword } = await import('./cognito');
    return forgotPassword(email);
  }, []);

  const handleConfirmForgotPassword = useCallback(async (email: string, code: string, newPassword: string) => {
    const { confirmForgotPassword } = await import('./cognito');
    return confirmForgotPassword(email, code, newPassword);
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        isLoading: !mounted || isLoading,
        accessToken,
        signIn: handleSignIn,
        signUp: handleSignUp,
        confirmSignUp: handleConfirmSignUp,
        signOut: handleSignOut,
        forgotPassword: handleForgotPassword,
        confirmForgotPassword: handleConfirmForgotPassword,
        refreshSession,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  // Return loading state if AuthProvider hasn't mounted yet
  if (context === undefined) {
    return {
      user: null,
      isAuthenticated: false,
      isLoading: true,
      accessToken: undefined,
      signIn: async () => ({ success: false, error: 'Auth not ready' }),
      signUp: async () => ({ success: false, error: 'Auth not ready' }),
      confirmSignUp: async () => ({ success: false, error: 'Auth not ready' }),
      signOut: async () => {},
      forgotPassword: async () => ({ success: false, error: 'Auth not ready' }),
      confirmForgotPassword: async () => ({ success: false, error: 'Auth not ready' }),
      refreshSession: async () => {},
    } as AuthContextType;
  }
  return context;
}

// Backwards compatibility alias
export const useSession = () => {
  const auth = useAuth();
  return {
    data: auth.user ? { user: auth.user } : null,
    status: auth.isLoading ? 'loading' : auth.isAuthenticated ? 'authenticated' : 'unauthenticated',
  };
};
