"use client";

import { useState, useCallback } from "react";

export interface Toast {
  id: string;
  title?: string;
  description?: string;
  variant?: "default" | "destructive";
}

interface ToastState {
  toasts: Toast[];
}

let toastCount = 0;
const listeners: Array<(state: ToastState) => void> = [];
let memoryState: ToastState = { toasts: [] };

function dispatch(toast: Toast) {
  memoryState = {
    toasts: [...memoryState.toasts, toast].slice(-5), // Keep last 5
  };
  listeners.forEach((listener) => listener(memoryState));

  // Auto-dismiss after 5 seconds
  setTimeout(() => {
    memoryState = {
      toasts: memoryState.toasts.filter((t) => t.id !== toast.id),
    };
    listeners.forEach((listener) => listener(memoryState));
  }, 5000);
}

export function useToast() {
  const [state, setState] = useState<ToastState>(memoryState);

  useState(() => {
    listeners.push(setState);
    return () => {
      const index = listeners.indexOf(setState);
      if (index > -1) listeners.splice(index, 1);
    };
  });

  const toast = useCallback(
    ({
      title,
      description,
      variant = "default",
    }: Omit<Toast, "id">) => {
      const id = String(toastCount++);
      dispatch({ id, title, description, variant });
      return id;
    },
    []
  );

  const dismiss = useCallback((toastId: string) => {
    memoryState = {
      toasts: memoryState.toasts.filter((t) => t.id !== toastId),
    };
    listeners.forEach((listener) => listener(memoryState));
  }, []);

  return {
    toast,
    dismiss,
    toasts: state.toasts,
  };
}

// Simple toast function for non-hook usage
export const toast = ({
  title,
  description,
  variant = "default",
}: Omit<Toast, "id">) => {
  const id = String(toastCount++);
  dispatch({ id, title, description, variant });
  return id;
};
