/**
 * Loading Spinner
 * Animated loading indicator
 */

import { cn } from '@/lib/utils';
import { Loader2 } from 'lucide-react';

interface SpinnerProps {
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl';
  className?: string;
  text?: string;
}

const sizeClasses = {
  xs: 'h-3 w-3',
  sm: 'h-4 w-4',
  md: 'h-6 w-6',
  lg: 'h-8 w-8',
  xl: 'h-12 w-12',
};

export function Spinner({ size = 'md', className, text }: SpinnerProps) {
  return (
    <div className="flex items-center gap-2">
      <Loader2 className={cn('animate-spin text-primary-500', sizeClasses[size], className)} />
      {text && <span className="text-sm text-gray-600">{text}</span>}
    </div>
  );
}

/**
 * Centered spinner for full containers
 */
export function SpinnerCenter({ size = 'lg', text }: SpinnerProps) {
  return (
    <div className="flex h-full w-full items-center justify-center p-8">
      <Spinner size={size} text={text} />
    </div>
  );
}

/**
 * Inline spinner for buttons
 */
export function SpinnerButton() {
  return <Spinner size="sm" className="mr-2" />;
}
