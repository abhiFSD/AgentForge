'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth-context';
import AppLayout from '@/components/layout/AppLayout';

export default function AuthenticatedLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const { isAuthenticated, isLoading, user } = useAuth();
  const router = useRouter();

  console.log('[Dashboard] Auth state:', { isLoading, isAuthenticated, hasUser: !!user });

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      console.log('[Dashboard] Not authenticated, redirecting to login...');
      router.push('/login');
    }
  }, [isAuthenticated, isLoading, router]);

  if (isLoading) {
    console.log('[Dashboard] Still loading auth...');
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-500" />
      </div>
    );
  }

  if (!isAuthenticated) {
    console.log('[Dashboard] Not authenticated, returning null');
    return null;
  }

  console.log('[Dashboard] Authenticated! Rendering dashboard');
  return <AppLayout>{children}</AppLayout>;
}
