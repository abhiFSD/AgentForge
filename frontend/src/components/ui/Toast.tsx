/**
 * Toast Notifications
 * Wrapper around sonner with custom styles
 */

'use client';

import { toast as sonnerToast, Toaster as SonnerToaster } from 'sonner';
import { CheckCircle2, XCircle, AlertCircle, Info } from 'lucide-react';

/**
 * Toast helper functions
 */
export const toast = {
  success: (message: string, description?: string) => {
    sonnerToast.success(message, {
      description,
      icon: <CheckCircle2 className="h-5 w-5" />,
    });
  },

  error: (message: string, description?: string) => {
    sonnerToast.error(message, {
      description,
      icon: <XCircle className="h-5 w-5" />,
    });
  },

  warning: (message: string, description?: string) => {
    sonnerToast.warning(message, {
      description,
      icon: <AlertCircle className="h-5 w-5" />,
    });
  },

  info: (message: string, description?: string) => {
    sonnerToast.info(message, {
      description,
      icon: <Info className="h-5 w-5" />,
    });
  },

  promise: <T,>(
    promise: Promise<T>,
    {
      loading,
      success,
      error,
    }: {
      loading: string;
      success: string | ((data: T) => string);
      error: string | ((error: any) => string);
    }
  ) => {
    return sonnerToast.promise(promise, {
      loading,
      success,
      error,
    });
  },

  loading: (message: string) => {
    return sonnerToast.loading(message);
  },

  dismiss: (id?: string | number) => {
    sonnerToast.dismiss(id);
  },
};

/**
 * Toaster component (already in providers.tsx)
 * Export for manual placement if needed
 */
export function Toaster() {
  return (
    <SonnerToaster
      position="top-right"
      expand={false}
      richColors
      closeButton
      toastOptions={{
        classNames: {
          toast: 'rounded-lg border shadow-lg',
          title: 'text-sm font-semibold',
          description: 'text-sm text-gray-600',
          actionButton: 'bg-primary-500 text-white',
          cancelButton: 'bg-gray-100 text-gray-600',
          closeButton: 'bg-white border border-gray-200',
        },
      }}
    />
  );
}
