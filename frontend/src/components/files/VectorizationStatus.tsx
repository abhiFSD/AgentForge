/**
 * Vectorization Status Badge
 * Shows processing status for file vectorization
 */

import { Badge } from '@/components/ui/badge';
import { Loader2, CheckCircle2, XCircle, Clock } from 'lucide-react';
import { cn } from '@/lib/utils';

interface VectorizationStatusProps {
  status: 'pending' | 'processing' | 'ready' | 'error';
  error?: string;
  progress?: number;
  className?: string;
}

export function VectorizationStatus({
  status,
  error,
  progress,
  className,
}: VectorizationStatusProps) {
  const variants = {
    pending: {
      icon: Clock,
      label: 'Pending',
      variant: 'secondary' as const,
      className: 'bg-gray-100 text-gray-600',
    },
    processing: {
      icon: Loader2,
      label: progress ? `Processing ${progress}%` : 'Processing',
      variant: 'secondary' as const,
      className: 'bg-yellow-100 text-yellow-700',
      animate: true,
    },
    ready: {
      icon: CheckCircle2,
      label: 'Ready',
      variant: 'default' as const,
      className: 'bg-green-100 text-green-700',
    },
    error: {
      icon: XCircle,
      label: 'Error',
      variant: 'destructive' as const,
      className: 'bg-red-100 text-red-700',
    },
  };

  const config = variants[status];
  const Icon = config.icon;

  return (
    <Badge
      variant={config.variant}
      className={cn(
        'flex items-center gap-1.5 text-xs font-medium',
        config.className,
        className
      )}
      title={error}
    >
      <Icon
        className={cn('h-3 w-3', config.animate && 'animate-spin')}
        aria-hidden="true"
      />
      <span>{config.label}</span>
    </Badge>
  );
}
