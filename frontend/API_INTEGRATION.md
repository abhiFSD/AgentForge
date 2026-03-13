# AgentForge - Frontend API Integration

**Status:** ✅ Complete  
**Date:** February 12, 2026

This document describes the complete API integration for the AgentForge frontend.

---

## 📦 What's Included

### 1. API Client (`src/lib/api/client.ts`)
- **Axios instance** with base URL configuration
- **Auth interceptor** - Automatically adds Clerk JWT token to requests
- **Error interceptor** - Handles errors consistently
- **Request/response logging** - Dev mode only
- **Retry logic** - Built into React Query (see below)

**Usage:**
```typescript
import apiClient from '@/lib/api/client';

// Auth token is automatically added
const response = await apiClient.get('/api/v1/workspaces');
```

### 2. API Modules (`src/lib/api/`)
Each module contains typed functions for all endpoints:

- **`workspaces.ts`** - Workspace CRUD operations
- **`folders.ts`** - Folder management with tree view
- **`files.ts`** - File upload/download/delete with progress tracking
- **`agents.ts`** - Agent creation, templates, stats
- **`chat.ts`** - Chat sessions, messages, **SSE streaming**
- **`integrations.ts`** - OAuth flows, integration management

**Example:**
```typescript
import { workspaceApi } from '@/lib/api';

// List workspaces
const workspaces = await workspaceApi.list();

// Create workspace
const newWorkspace = await workspaceApi.create({ name: 'My Workspace' });

// Delete workspace
await workspaceApi.delete(workspaceId);
```

### 3. React Query Setup (`src/lib/query.ts`)
- **QueryClient** with optimized defaults
- **Query keys factory** for consistent cache keys
- **Retry configuration** - Don't retry auth errors (401), retry server errors (5xx)
- **Stale time** - 1 minute
- **Cache time** - 5 minutes

**Query Keys:**
```typescript
import { queryKeys } from '@/lib/query';

queryKeys.workspaces.all           // ['workspaces']
queryKeys.workspaces.detail(id)    // ['workspaces', id]
queryKeys.agents.all(workspaceId)  // ['agents', workspaceId]
queryKeys.chat.messages(sessionId) // ['chat-messages', sessionId]
```

### 4. React Hooks (`src/hooks/`)

#### Workspace Hooks
```typescript
import { useWorkspaces, useCreateWorkspace, useDeleteWorkspace } from '@/hooks';

function MyComponent() {
  const { data: workspaces, isLoading } = useWorkspaces();
  const createWorkspace = useCreateWorkspace();
  const deleteWorkspace = useDeleteWorkspace();

  const handleCreate = () => {
    createWorkspace.mutate({ name: 'New Workspace' });
    // Shows success toast automatically
  };

  return <div>...</div>;
}
```

#### Chat Hooks with Streaming
```typescript
import { useSendMessageStream } from '@/hooks';

function ChatComponent() {
  const { sendMessage, isStreaming, streamedContent } = useSendMessageStream();

  const handleSend = async (message: string) => {
    await sendMessage(
      { message, agent_id: agentId },
      (chunk) => {
        if (chunk.type === 'token') {
          // Content is automatically accumulated in streamedContent
        }
        if (chunk.type === 'tool_call') {
          console.log('Tool called:', chunk.tool_call);
        }
      }
    );
  };

  return (
    <div>
      {isStreaming && <p>{streamedContent}</p>}
    </div>
  );
}
```

### 5. TypeScript Types (`src/types/api.ts`)
All API types re-exported from individual modules for easy import:

```typescript
import type { 
  Workspace, 
  Agent, 
  ChatMessage, 
  StreamChunk 
} from '@/types/api';
```

### 6. UI Components

#### Error Boundary (`src/components/ErrorBoundary.tsx`)
- Catches React errors
- Shows user-friendly error UI
- Logs to Sentry in production
- "Try Again" button

**Usage:**
```typescript
import { ErrorBoundary } from '@/components/ErrorBoundary';

<ErrorBoundary>
  <YourComponent />
</ErrorBoundary>
```

#### Loading States (`src/components/ui/`)

**Skeleton:**
```typescript
import { Skeleton, SkeletonCard, SkeletonText } from '@/components/ui/Skeleton';

<Skeleton variant="text" width="60%" height={20} />
<SkeletonCard />
<SkeletonText lines={3} />
```

**Spinner:**
```typescript
import { Spinner, SpinnerCenter } from '@/components/ui/Spinner';

<Spinner size="md" text="Loading..." />
<SpinnerCenter size="lg" />
```

**Page Loader:**
```typescript
import { PageLoader, SectionLoader } from '@/components/ui/PageLoader';

<PageLoader text="Loading workspace..." />
<SectionLoader text="Loading files..." />
```

#### Toast Notifications (`src/components/ui/Toast.tsx`)
Built on **sonner** with custom styles:

```typescript
import { toast } from '@/components/ui/Toast';

// Success
toast.success('File uploaded', 'Your file is ready');

// Error
toast.error('Upload failed', 'Please try again');

// Warning
toast.warning('Storage limit reached', 'Upgrade to Pro');

// Info
toast.info('Processing', 'Vectorization in progress');

// Promise (auto success/error)
toast.promise(
  uploadFile(),
  {
    loading: 'Uploading...',
    success: 'Uploaded!',
    error: 'Upload failed',
  }
);
```

### 7. Environment Variables (`.env.local.example`)

Required variables:
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_xxx
CLERK_SECRET_KEY=sk_test_xxx
NEXT_PUBLIC_ENVIRONMENT=development
```

Optional:
```bash
NEXT_PUBLIC_SENTRY_DSN=
NEXT_PUBLIC_POSTHOG_KEY=
```

### 8. Providers (`src/app/providers.tsx`)
- **ClerkProvider** - Authentication
- **QueryClientProvider** - React Query
- **ErrorBoundary** - Error handling
- **AuthTokenSync** - Auto-sync Clerk token to API client
- **Toaster** - Toast notifications
- **React Query Devtools** - Dev mode only

---

## 🎯 Usage Examples

### File Upload with Progress
```typescript
import { fileApi } from '@/lib/api';
import { toast } from '@/components/ui/Toast';

async function uploadFile(folderId: string, file: File) {
  const toastId = toast.loading('Uploading file...');

  try {
    const uploadedFile = await fileApi.upload(folderId, file, (progress) => {
      console.log(`Upload progress: ${progress}%`);
    });

    toast.success('File uploaded', uploadedFile.name);
  } catch (error) {
    toast.error('Upload failed');
  } finally {
    toast.dismiss(toastId);
  }
}
```

### Chat with Streaming
```typescript
import { useSendMessageStream } from '@/hooks';

function ChatInterface() {
  const { sendMessage, isStreaming, streamedContent } = useSendMessageStream();
  const [messages, setMessages] = useState<ChatMessage[]>([]);

  const handleSend = async (text: string) => {
    // Add user message immediately
    setMessages((prev) => [
      ...prev,
      { role: 'user', content: text, id: Date.now().toString() },
    ]);

    // Stream assistant response
    await sendMessage({ message: text, agent_id: agentId }, (chunk) => {
      if (chunk.type === 'done') {
        // Add final message to list
        setMessages((prev) => [
          ...prev,
          { role: 'assistant', content: streamedContent, id: Date.now().toString() },
        ]);
      }
    });
  };

  return (
    <div>
      {messages.map((msg) => (
        <div key={msg.id}>{msg.content}</div>
      ))}
      {isStreaming && <div className="animate-pulse">{streamedContent}</div>}
    </div>
  );
}
```

### Optimistic Updates
```typescript
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { folderApi } from '@/lib/api';
import { queryKeys } from '@/lib/query';

function useCreateFolder() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: folderApi.create,
    onMutate: async (newFolder) => {
      // Cancel outgoing refetches
      await queryClient.cancelQueries({ 
        queryKey: queryKeys.folders.all(newFolder.workspace_id) 
      });

      // Snapshot previous value
      const previous = queryClient.getQueryData(
        queryKeys.folders.all(newFolder.workspace_id)
      );

      // Optimistically update
      queryClient.setQueryData(
        queryKeys.folders.all(newFolder.workspace_id),
        (old: any) => [...old, { ...newFolder, id: 'temp-id' }]
      );

      return { previous };
    },
    onError: (err, newFolder, context) => {
      // Rollback on error
      queryClient.setQueryData(
        queryKeys.folders.all(newFolder.workspace_id),
        context?.previous
      );
    },
    onSettled: (data, error, variables) => {
      // Refetch after error or success
      queryClient.invalidateQueries({ 
        queryKey: queryKeys.folders.all(variables.workspace_id) 
      });
    },
  });
}
```

### OAuth Integration Flow
```typescript
import { integrationApi } from '@/lib/api';

async function connectGoogleCalendar() {
  // Step 1: Initialize OAuth
  const { auth_url, state } = await integrationApi.initOAuth('google_calendar');

  // Step 2: Open auth window
  const authWindow = window.open(auth_url, '_blank', 'width=600,height=800');

  // Step 3: Listen for callback
  window.addEventListener('message', async (event) => {
    if (event.data.type === 'oauth_callback') {
      const { code, state: returnedState } = event.data;

      if (returnedState === state) {
        // Step 4: Complete OAuth
        const integration = await integrationApi.completeOAuth({ code, state });
        toast.success('Google Calendar connected');
      }
    }
  });
}
```

---

## 🔒 Authentication Flow

1. User signs in with **Clerk**
2. **AuthTokenSync** component (in providers.tsx) gets JWT token from Clerk
3. Token is stored in global variable and updated every 30 seconds
4. **API client interceptor** adds token to all requests automatically
5. If token expires (401), user is redirected to `/login`

---

## 🛠️ Error Handling

### API Errors
- **401 Unauthorized** → Redirect to login
- **429 Rate Limit** → Show error toast with limit info
- **5xx Server Errors** → Show generic error, retry automatically (React Query)
- **Network Errors** → Show "Check your connection" message

### React Errors
- **ErrorBoundary** catches render errors
- Shows user-friendly error page
- "Try Again" button to reset state
- Error details shown in dev mode only

### Validation Errors
- Handled at form level (not included in this integration)
- Use **react-hook-form** with **zod** for client-side validation

---

## 📊 Performance

- **Stale time:** 1 minute (data considered fresh)
- **Cache time:** 5 minutes (inactive queries kept in memory)
- **Retry logic:** 2 retries for server errors, exponential backoff
- **Request deduplication:** React Query automatically deduplicates concurrent requests
- **Optimistic updates:** Supported via `onMutate` callback

---

## 🧪 Testing

To test the integration:

1. **Start backend:** `cd backend && uvicorn app.main:app --reload`
2. **Start frontend:** `cd frontend && npm run dev`
3. **Test auth flow:** Sign up → should create workspace automatically
4. **Test file upload:** Upload PDF → check vectorization status
5. **Test chat streaming:** Send message → should stream word-by-word
6. **Test error handling:** Disconnect internet → should show error toast

---

## 📝 Next Steps

1. **Create UI components** using these hooks (AgentCard, ChatContainer, etc.)
2. **Add form validation** with react-hook-form + zod
3. **Implement optimistic updates** for better UX
4. **Add analytics** tracking (PostHog or GA)
5. **Set up Sentry** for error tracking in production
6. **Write E2E tests** with Playwright

---

## 🎉 Summary

✅ **API Client** - Axios with auth, error handling, logging  
✅ **API Modules** - All endpoints typed and ready to use  
✅ **React Query** - Caching, retries, invalidation  
✅ **React Hooks** - Easy data fetching with mutations  
✅ **Error Boundary** - Catch React errors gracefully  
✅ **Loading States** - Skeletons, spinners, page loaders  
✅ **Toast Notifications** - Success/error/warning/info  
✅ **Environment Config** - All required env vars documented  
✅ **Providers** - QueryClient, Clerk, ErrorBoundary, Toaster  
✅ **TypeScript Types** - Full type safety  
✅ **Utility Functions** - formatBytes, formatDate, etc.

**Total files created:** 20+  
**Total lines of code:** ~2500+

Ready for integration with UI components! 🚀
