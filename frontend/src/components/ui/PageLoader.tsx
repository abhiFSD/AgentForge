/**
 * Page Loader
 * Full-page loading overlay
 */

'use client';

import { Spinner } from './Spinner';
import { cn } from '@/lib/utils';

interface PageLoaderProps {
  text?: string;
  overlay?: boolean;
}

export function PageLoader({ text = 'Loading...', overlay = false }: PageLoaderProps) {
  return (
    <div
      className={cn(
        'flex min-h-screen items-center justify-center',
        overlay && 'fixed inset-0 z-50 bg-white/80 backdrop-blur-sm'
      )}
    >
      <div className="flex flex-col items-center gap-4">
        <Spinner size="xl" />
        {text && <p className="text-sm font-medium text-gray-600">{text}</p>}
      </div>
    </div>
  );
}

/**
 * Inline page section loader
 */
export function SectionLoader({ text }: { text?: string }) {
  return (
    <div className="flex min-h-[400px] items-center justify-center">
      <Spinner size="lg" text={text} />
    </div>
  );
}

/**
 * Small inline loader
 */
export function InlineLoader({ text }: { text?: string }) {
  return (
    <div className="flex items-center justify-center py-8">
      <Spinner size="md" text={text} />
    </div>
  );
}
