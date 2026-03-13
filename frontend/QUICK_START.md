# Frontend API Integration - Quick Start

## 🚀 Get Started

### 1. Install Dependencies
```bash
cd projects/agentforge/frontend
npm install
```

### 2. Configure Environment
```bash
cp .env.local.example .env.local
# Edit .env.local with your values
```

Required values:
- `NEXT_PUBLIC_API_URL` - Backend URL (http://localhost:8000)
- `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` - From Clerk dashboard
- `CLERK_SECRET_KEY` - From Clerk dashboard

### 3. Start Development Server
```bash
npm run dev
```

---

## 📚 Common Patterns

### Fetch Data
```typescript
import { useWorkspaces } from '@/hooks';

function MyComponent() {
  const { data, isLoading, error } = useWorkspaces();

  if (isLoading) return <Spinner />;
  if (error) return <div>Error: {error.message}</div>;

  return <div>{data?.map(w => w.name)}</div>;
}
```

### Mutate Data
```typescript
import { useCreateWorkspace } from '@/hooks';
import { toast } from '@/components/ui/Toast';

function CreateButton() {
  const create = useCreateWorkspace();

  const handleClick = () => {
    create.mutate(
      { name: 'New Workspace' },
      {
        onSuccess: (workspace) => {
          console.log('Created:', workspace.id);
        },
      }
    );
  };

  return (
    <button onClick={handleClick} disabled={create.isPending}>
      {create.isPending ? 'Creating...' : 'Create'}
    </button>
  );
}
```

### Upload File
```typescript
import { fileApi } from '@/lib/api';

async function handleUpload(file: File, folderId: string) {
  const uploadedFile = await fileApi.upload(folderId, file, (progress) => {
    console.log(`${progress}%`);
  });
  
  console.log('Uploaded:', uploadedFile.id);
}
```

### Stream Chat
```typescript
import { useSendMessageStream } from '@/hooks';

function Chat() {
  const { sendMessage, isStreaming, streamedContent } = useSendMessageStream();

  const handleSend = async (text: string) => {
    await sendMessage(
      { message: text },
      (chunk) => {
        if (chunk.type === 'token') {
          // Content auto-accumulates in streamedContent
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

### Show Toast
```typescript
import { toast } from '@/components/ui/Toast';

toast.success('Success!');
toast.error('Error!');
toast.warning('Warning!');
toast.info('Info!');
```

---

## 📁 File Structure

```
src/
├── lib/
│   ├── api/
│   │   ├── client.ts          # Axios instance
│   │   ├── workspaces.ts      # Workspace endpoints
│   │   ├── folders.ts         # Folder endpoints
│   │   ├── files.ts           # File endpoints
│   │   ├── agents.ts          # Agent endpoints
│   │   ├── chat.ts            # Chat + streaming
│   │   ├── integrations.ts    # Integration endpoints
│   │   └── index.ts           # Exports
│   ├── query.ts               # React Query config
│   └── utils.ts               # Utility functions
├── hooks/
│   ├── useWorkspaces.ts       # Workspace hooks
│   ├── useChat.ts             # Chat hooks
│   └── index.ts               # Exports
├── types/
│   └── api.ts                 # TypeScript types
├── components/
│   ├── ErrorBoundary.tsx      # Error handling
│   └── ui/
│       ├── Skeleton.tsx       # Loading skeleton
│       ├── Spinner.tsx        # Loading spinner
│       ├── PageLoader.tsx     # Full page loader
│       └── Toast.tsx          # Toast notifications
└── app/
    └── providers.tsx          # App providers
```

---

## 🔑 Key Features

✅ **Auto Auth** - Clerk JWT token added to all requests  
✅ **Type Safety** - Full TypeScript types for all API responses  
✅ **Error Handling** - Automatic error toasts and retry logic  
✅ **Caching** - Smart caching with React Query  
✅ **Streaming** - Server-sent events for chat streaming  
✅ **File Upload** - Progress tracking and S3 support  
✅ **Loading States** - Skeleton loaders and spinners  
✅ **Toast Notifications** - Success/error/warning/info  

---

## 🐛 Troubleshooting

### "Not authenticated" error
- Check Clerk is configured in `.env.local`
- Verify user is signed in
- Check browser console for token errors

### API requests failing
- Verify backend is running (`http://localhost:8000`)
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Open browser DevTools → Network tab to see requests

### TypeScript errors
- Run `npm run type-check`
- Verify all dependencies installed
- Check imports match file paths

---

## 📖 Full Documentation

See `API_INTEGRATION.md` for complete documentation.
