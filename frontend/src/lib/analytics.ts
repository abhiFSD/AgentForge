/**
 * Analytics Integration (PostHog + Google Analytics)
 * 
 * Tracks user behavior, page views, and custom events.
 */

import posthog from "posthog-js";

// Initialize flags
let isInitialized = false;

/**
 * Initialize analytics SDKs
 */
export function initAnalytics() {
  const posthogKey = process.env.NEXT_PUBLIC_POSTHOG_KEY;
  const environment = process.env.NEXT_PUBLIC_ENVIRONMENT || "development";
  
  // Skip in development unless explicitly enabled
  if (environment === "development" && !process.env.NEXT_PUBLIC_ENABLE_ANALYTICS) {
    console.log("Analytics disabled in development");
    return;
  }
  
  // Initialize PostHog
  if (posthogKey) {
    posthog.init(posthogKey, {
      api_host: process.env.NEXT_PUBLIC_POSTHOG_HOST || "https://app.posthog.com",
      
      // Privacy settings
      capture_pageview: false, // Manual page view tracking
      capture_pageleave: true,
      autocapture: false, // Manual event tracking only
      
      // Session recording (optional)
      disable_session_recording: environment !== "production",
      
      // Performance
      loaded: (posthog) => {
        if (environment === "development") posthog.debug();
      },
    });
    
    isInitialized = true;
    console.log("PostHog initialized");
  }
  
  // Initialize Google Analytics (if configured)
  const gaId = process.env.NEXT_PUBLIC_GA_ID;
  if (gaId && typeof window !== "undefined") {
    // Load GA script
    const script = document.createElement("script");
    script.src = `https://www.googletagmanager.com/gtag/js?id=${gaId}`;
    script.async = true;
    document.head.appendChild(script);
    
    // Initialize dataLayer
    window.dataLayer = window.dataLayer || [];
    function gtag(...args: any[]) {
      window.dataLayer.push(arguments);
    }
    gtag("js", new Date());
    gtag("config", gaId, {
      send_page_view: false, // Manual page view tracking
    });
    
    console.log("Google Analytics initialized");
  }
}

/**
 * Track page view
 */
export function trackPageView(url?: string) {
  if (!isInitialized) return;
  
  const path = url || window.location.pathname;
  
  // PostHog
  posthog.capture("$pageview", {
    $current_url: path,
  });
  
  // Google Analytics
  if (window.gtag) {
    window.gtag("event", "page_view", {
      page_path: path,
    });
  }
}

/**
 * Identify user (should be called after login)
 */
export function identifyUser(
  userId: string,
  properties?: {
    email?: string;
    name?: string;
    plan?: string;
    signupDate?: string;
    [key: string]: any;
  }
) {
  if (!isInitialized) return;
  
  // PostHog
  posthog.identify(userId, properties);
  
  // Google Analytics
  if (window.gtag) {
    window.gtag("set", "user_properties", {
      user_id: userId,
      ...properties,
    });
  }
}

/**
 * Reset user identity (on logout)
 */
export function resetUser() {
  if (!isInitialized) return;
  
  posthog.reset();
}

/**
 * Track custom event
 */
export function trackEvent(
  eventName: string,
  properties?: Record<string, any>
) {
  if (!isInitialized) return;
  
  // PostHog
  posthog.capture(eventName, properties);
  
  // Google Analytics
  if (window.gtag) {
    window.gtag("event", eventName, properties);
  }
}

// ============================================
// Pre-defined Event Tracking Functions
// ============================================

/**
 * Track user signup
 */
export function trackSignup(method: "email" | "google" | "github" = "email") {
  trackEvent("user_signup", {
    method,
    timestamp: new Date().toISOString(),
  });
}

/**
 * Track workspace creation
 */
export function trackWorkspaceCreated(workspaceId: string, name: string) {
  trackEvent("workspace_created", {
    workspace_id: workspaceId,
    workspace_name: name,
  });
}

/**
 * Track file upload
 */
export function trackFileUploaded(
  fileId: string,
  fileType: string,
  sizeBytes: number,
  folderId: string
) {
  trackEvent("file_uploaded", {
    file_id: fileId,
    file_type: fileType,
    size_bytes: sizeBytes,
    size_mb: (sizeBytes / (1024 * 1024)).toFixed(2),
    folder_id: folderId,
  });
}

/**
 * Track agent creation
 */
export function trackAgentCreated(
  agentId: string,
  name: string,
  fromTemplate?: string
) {
  trackEvent("agent_created", {
    agent_id: agentId,
    agent_name: name,
    from_template: fromTemplate || null,
  });
}

/**
 * Track chat message sent
 */
export function trackMessageSent(
  sessionId: string,
  agentId: string,
  messageLength: number
) {
  trackEvent("message_sent", {
    session_id: sessionId,
    agent_id: agentId,
    message_length: messageLength,
  });
}

/**
 * Track integration connected
 */
export function trackIntegrationConnected(
  integrationType: string,
  integrationId: string
) {
  trackEvent("integration_connected", {
    integration_type: integrationType,
    integration_id: integrationId,
  });
}

/**
 * Track plan upgrade
 */
export function trackPlanUpgrade(
  fromPlan: string,
  toPlan: string,
  billingCycle: "monthly" | "annual"
) {
  trackEvent("plan_upgraded", {
    from_plan: fromPlan,
    to_plan: toPlan,
    billing_cycle: billingCycle,
    revenue: getPlanPrice(toPlan, billingCycle),
  });
}

/**
 * Track feature usage
 */
export function trackFeatureUsed(featureName: string, metadata?: Record<string, any>) {
  trackEvent("feature_used", {
    feature_name: featureName,
    ...metadata,
  });
}

/**
 * Track error
 */
export function trackError(
  errorType: string,
  errorMessage: string,
  context?: Record<string, any>
) {
  trackEvent("error_occurred", {
    error_type: errorType,
    error_message: errorMessage,
    ...context,
  });
}

// ============================================
// Helper Functions
// ============================================

function getPlanPrice(plan: string, cycle: "monthly" | "annual"): number {
  const prices: Record<string, { monthly: number; annual: number }> = {
    starter: { monthly: 12, annual: 120 },
    pro: { monthly: 49, annual: 490 },
    team: { monthly: 199, annual: 1990 },
  };
  
  return prices[plan]?.[cycle] || 0;
}

// ============================================
// TypeScript Declarations
// ============================================

declare global {
  interface Window {
    dataLayer: any[];
    gtag: (...args: any[]) => void;
  }
}
