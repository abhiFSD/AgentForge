# AgentForge Frontend - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Prerequisites
- Node.js 18+ installed
- npm or yarn
- Backend API running (or mock endpoints)

### Step 1: Install Dependencies

```bash
cd projects/agentforge/frontend
npm install
```

### Step 2: Configure Environment

Create `.env.local` in the frontend directory:

```env
# API Configuration
NEXT_PUBLIC_API_URL=http://localhost:8000

# Clerk Authentication (when ready)
# NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_...
```

### Step 3: Run Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

### Step 4: Test the Interface

#### Option A: With Backend Running
1. Navigate to `/chat`
2. Send a message
3. See streaming response

#### Option B: Mock Mode (No Backend)
The components will work but API calls will fail gracefully.
You can still:
- See the UI
- Test component interactions
- Verify responsive design
- Check animations

---

## 📁 File Structure Overview

```
frontend/
├── src/
│   ├── app/
│   │   ├── (app)/
│   │   │   ├── chat/
│   │   │   │   ├── page.tsx              ← Start here
│   │   │   │   └── [sessionId]/page.tsx
│   │   │   └── agents/
│   │   │       └── [agentId]/chat/page.tsx
│   │   └── globals.css
│   ├── components/chat/
│   │   ├── ChatContainer.tsx             ← Main component
│   │   ├── MessageList.tsx
│   │   ├── MessageBubble.tsx
│   │   ├── ChatInput.tsx
│   │   ├── SourceCitation.tsx
│   │   ├── ToolExecutionIndicator.tsx
│   │   └── StreamingText.tsx
│   ├── hooks/
│   │   ├── useChat.ts                    ← Main hook
│   │   ├── useStreamingResponse.ts
│   │   └── useChatSessions.ts
│   ├── lib/
│   │   └── chat-api.ts                   ← API client
│   ├── stores/
│   │   └── chat-store.ts                 ← State management
│   └── types/
│       └── chat.ts                       ← Type definitions
```

---

## 🎯 Quick Component Usage

### Basic Chat

```tsx
import { ChatContainer } from '@/components/chat/ChatContainer';

export default function MyChat() {
  return <ChatContainer />;
}
```

### Agent Chat

```tsx
import { ChatContainer } from '@/components/chat/ChatContainer';

export default function AgentChat() {
  const agent = {
    id: 'agent-1',
    name: 'PDF Analyzer',
    avatar: '📄',
    description: 'Analyze PDF documents',
    // ... other fields
  };

  return (
    <ChatContainer
      agentId={agent.id}
      agent={agent}
    />
  );
}
```

### Session Chat

```tsx
import { ChatContainer } from '@/components/chat/ChatContainer';

export default function SessionChat({ sessionId }) {
  return <ChatContainer sessionId={sessionId} />;
}
```

---

## 🔧 Common Tasks

### Add a New Message Type

1. Update `src/types/chat.ts`:
```typescript
export type MessageRole = 'user' | 'assistant' | 'tool' | 'system' | 'custom';
```

2. Update `MessageBubble.tsx`:
```typescript
const isCustom = message.role === 'custom';
// Add custom styling
```

### Customize Styling

Edit `src/app/globals.css` or component classes directly.

Example - Change primary color:
```css
/* In tailwind.config.ts */
colors: {
  primary: {
    500: '#YOUR_COLOR',
  }
}
```

### Add a New Tool Indicator

Edit `src/components/chat/ToolExecutionIndicator.tsx`:
```typescript
// Add new tool name mapping
function formatToolName(name: string): string {
  const names = {
    'pdf_extract': 'PDF Extract',
    'your_new_tool': 'Your Tool Name',
  };
  return names[name] || name;
}
```

### Modify Streaming Speed

Edit `src/components/chat/StreamingText.tsx`:
```typescript
<StreamingText
  text={content}
  speed={5}  // Higher = faster
/>
```

---

## 🐛 Troubleshooting

### "Module not found" errors
```bash
npm install
npm run dev
```

### Streaming not working
- Check backend is running on port 8000
- Check `NEXT_PUBLIC_API_URL` in `.env.local`
- Check browser console for errors

### Authentication errors
- Replace mock auth in `src/lib/chat-api.ts`
- Integrate Clerk (see IMPLEMENTATION_NOTES.md)

### TypeScript errors
```bash
npm run type-check
```

### Styling not applied
```bash
# Rebuild Tailwind
npm run dev
```

---

## 📚 Next Steps

1. **Read the Full Docs:** `README.md` for complete documentation
2. **Integration Notes:** `IMPLEMENTATION_NOTES.md` for backend integration
3. **Customize:** Modify components to match your design
4. **Test:** Run through the testing checklist
5. **Deploy:** Follow Vercel deployment guide

---

## 🆘 Need Help?

- Check `README.md` for detailed component docs
- Check `IMPLEMENTATION_NOTES.md` for integration guides
- Check frontend spec: `../FRONTEND_SPEC.md`
- Check task breakdown: `../TASKS.md`

---

**Happy Coding! 🎉**
