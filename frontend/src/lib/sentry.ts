/**
 * Sentry SDK Integration for Frontend Error Tracking
 * 
 * Initializes Sentry for React/Next.js error monitoring.
 */

import * as Sentry from "@sentry/nextjs";

/**
 * Initialize Sentry SDK
 * 
 * Features:
 * - Error tracking with React error boundaries
 * - Performance monitoring
 * - Session replay (optional)
 * - User context from Clerk
 * - Source maps for readable stack traces
 */
export function initSentry() {
  const dsn = process.env.NEXT_PUBLIC_SENTRY_DSN;
  const environment = process.env.NEXT_PUBLIC_ENVIRONMENT || "development";
  
  if (!dsn) {
    console.log("Sentry DSN not configured, skipping initialization");
    return;
  }

  Sentry.init({
    dsn,
    environment,
    
    // Release tracking (automatically set by Vercel)
    release: process.env.NEXT_PUBLIC_VERCEL_GIT_COMMIT_SHA,
    
    // Performance monitoring
    tracesSampleRate: getTracesSampleRate(environment),
    
    // Session replay (captures user interactions)
    replaysSessionSampleRate: environment === "production" ? 0.1 : 0,
    replaysOnErrorSampleRate: 1.0, // Capture all sessions with errors
    
    integrations: [
      new Sentry.Replay({
        maskAllText: true,
        blockAllMedia: true,
      }),
      new Sentry.BrowserTracing({
        tracePropagationTargets: [
          "localhost",
          /^https:\/\/agentforge\.com/,
          /^https:\/\/api\.agentforge\.com/,
        ],
      }),
    ],
    
    // Error filtering
    beforeSend: beforeSend,
    beforeSendTransaction: beforeSendTransaction,
    
    // Ignore specific errors
    ignoreErrors: [
      // Browser extensions
      "top.GLOBALS",
      "chrome-extension://",
      "moz-extension://",
      
      // Network errors
      "NetworkError",
      "Failed to fetch",
      
      // React hydration mismatches (usually harmless)
      "Hydration failed",
      "Text content does not match",
    ],
    
    // Don't send PII
    sendDefaultPii: false,
  });

  console.log(`Sentry initialized: ${environment}`);
}

/**
 * Get appropriate traces sample rate based on environment
 */
function getTracesSampleRate(environment: string): number {
  switch (environment) {
    case "production":
      return 0.1; // 10% in production
    case "staging":
      return 0.5; // 50% in staging
    default:
      return 1.0; // 100% in development
  }
}

/**
 * Filter events before sending to Sentry
 */
function beforeSend(event: Sentry.Event, hint: Sentry.EventHint): Sentry.Event | null {
  // Filter out specific errors
  if (event.exception?.values) {
    const error = event.exception.values[0];
    
    // Don't send expected/handled errors
    if (error.type === "ChunkLoadError") {
      return null; // Deployment-related, usually safe to ignore
    }
  }
  
  // Sanitize sensitive data from event
  if (event.request?.headers) {
    delete event.request.headers["Authorization"];
    delete event.request.headers["Cookie"];
  }
  
  return event;
}

/**
 * Filter transactions before sending
 */
function beforeSendTransaction(event: Sentry.Event): Sentry.Event | null {
  // Don't track health check requests
  if (event.transaction?.includes("/health")) {
    return null;
  }
  
  return event;
}

/**
 * Set user context for Sentry events
 */
export function setUserContext(userId: string, email?: string) {
  Sentry.setUser({
    id: userId,
    email: email,
  });
}

/**
 * Clear user context (on logout)
 */
export function clearUserContext() {
  Sentry.setUser(null);
}

/**
 * Add custom context to events
 */
export function setContext(key: string, data: Record<string, any>) {
  Sentry.setContext(key, data);
}

/**
 * Manually capture an exception
 */
export function captureException(error: Error, context?: Record<string, any>) {
  Sentry.captureException(error, {
    contexts: context ? { custom: context } : undefined,
  });
}

/**
 * Capture a message event
 */
export function captureMessage(
  message: string,
  level: Sentry.SeverityLevel = "info",
  context?: Record<string, any>
) {
  Sentry.captureMessage(message, {
    level,
    contexts: context ? { custom: context } : undefined,
  });
}

/**
 * Add a breadcrumb for context
 */
export function addBreadcrumb(
  message: string,
  category: string = "default",
  level: Sentry.SeverityLevel = "info",
  data?: Record<string, any>
) {
  Sentry.addBreadcrumb({
    message,
    category,
    level,
    data,
  });
}
