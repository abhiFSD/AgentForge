/**
 * App Providers
 * Wrap app with necessary providers
 */

'use client';

import { QueryClientProvider } from '@tanstack/react-query';
import { ReactQueryDevtools } from '@tanstack/react-query-devtools';
import { queryClient } from '@/lib/query';
import { Toaster } from '@/components/ui/Toast';
import { ErrorBoundary } from '@/components/ErrorBoundary';
import { AuthProvider } from '@/lib/auth-context';

/**
 * Main providers component
 */
export function Providers({ children }: { children: React.ReactNode }) {
  return (
    <AuthProvider>
      <QueryClientProvider client={queryClient}>
        <ErrorBoundary>
          {children}
          <Toaster />
          {process.env.NEXT_PUBLIC_ENVIRONMENT === 'development' && (
            <ReactQueryDevtools initialIsOpen={false} />
          )}
        </ErrorBoundary>
      </QueryClientProvider>
    </AuthProvider>
  );
}
