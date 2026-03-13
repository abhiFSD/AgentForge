# Frontend Chat Interface - Implementation Notes

## ✅ Completed Implementation

### 1. Type System (src/types/chat.ts)
**Comprehensive TypeScript definitions for:**
- Message types (user, assistant, tool, system)
- Message states (sending, sent, error, streaming)
- Chat sessions
- Agents
- Sources (RAG)
- Tool calls
- File attachments
- Stream chunks

**Why this matters:**
- Type safety throughout the application
- IntelliSense support in IDE
- Catch errors at compile time
- Self-documenting code

---

### 2. State Management (src/stores/chat-store.ts)
**Zustand store with:**
- Session management
- Message storage (keyed by sessionId)
- UI state (loading, streaming, errors)
- Optimistic updates
- Persistence to localStorage

**Key features:**
- Devtools integration for debugging
- Partial persistence (sessions only, not messages)
- Message manipulation (add, update, delete, append)
- Tool call tracking
- Source management

**Why Zustand:**
- Simpler than Redux
- Better performance than Context
- Built-in persistence
- TypeScript-first
- Minimal boilerplate

---

### 3. API Client (src/lib/chat-api.ts)
**Complete API integration with:**
- Chat sessions CRUD
- Message sending with streaming (SSE)
- Agent queries
- File upload (presigned URLs)
- Authentication headers

**Streaming Implementation:**
- EventSource for Server-Sent Events
- Chunk-by-chunk processing
- Error handling with fallback
- Connection cleanup

**Mock Auth Note:**
```typescript
async function getAuthToken(): Promise<string> {
  // TODO: Replace with actual Clerk integration
  // const { getToken } = useAuth();
  // return await getToken();
  return 'mock-token';
}
```

---

### 4. Custom Hooks

#### useStreamingResponse
**Purpose:** Handle SSE streaming with state updates

**Features:**
- EventSource management
- Chunk type handling (start, content, tool_call, sources, done, error)
- Auto-close on completion
- Error recovery
- Memory cleanup

**Integration points:**
- Updates Zustand store directly
- Handles different chunk types
- Manages streaming state

#### useChat
**Purpose:** Main chat logic and orchestration

**Features:**
- Message sending with optimistic updates
- Session creation/management
- Auto-load messages on mount
- Regenerate responses
- Delete messages
- Error handling

**Optimistic Updates:**
1. Add user message immediately (status: sending)
2. Add placeholder assistant message (status: streaming)
3. Start streaming
4. Update on success/error

#### useChatSessions
**Purpose:** Session list management

**Features:**
- Load/refresh sessions
- Create/update/delete sessions
- Rename sessions
- Grouped sessions (Today, Yesterday, Last 7 days, Older)
- Auto-load on mount

---

### 5. Components

#### ChatContainer (Main Orchestrator)
**Responsibilities:**
- Coordinate all child components
- Manage session lifecycle
- Handle errors
- Route actions

**Props:**
```typescript
{
  sessionId?: string;        // Continue existing session
  agentId?: string;          // Use specific agent
  agent?: Agent;             // Agent data (for display)
  onSettingsClick?: () => void;
  onRenameSession?: () => void;
  onDeleteSession?: () => void;
}
```

**Child components:**
- ChatHeader (agent info, actions)
- MessageList (message history)
- ChatInput (send messages)

#### MessageList (Scroll Management)
**Features:**
- Auto-scroll on new messages
- Detect manual scroll to prevent auto-scroll
- Infinite scroll for history
- Empty state with suggestions
- Scroll-to-bottom button
- Loading indicators

**Scroll Logic:**
```typescript
const checkIfNearBottom = () => {
  const threshold = 100; // pixels from bottom
  const position = container.scrollHeight - container.scrollTop - container.clientHeight;
  return position < threshold;
};
```

#### MessageBubble (Rich Message Display)
**Features:**
- User/assistant/tool styling
- Markdown rendering with syntax highlighting
- Streaming text animation
- Tool execution indicators
- Source citations
- Message actions (copy, regenerate, delete)
- Error states

**Markdown:**
- react-markdown for parsing
- react-syntax-highlighter for code blocks
- Custom styling for user vs assistant
- Link handling (new tab)

#### ChatInput (Message Input)
**Features:**
- Auto-resizing textarea
- Keyboard shortcuts (Enter/Shift+Enter)
- File upload with drag & drop
- File validation (size, type)
- Upload progress
- Send button state

**Keyboard handling:**
```typescript
const handleKeyDown = (e: KeyboardEvent) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    handleSend();
  }
};
```

#### SourceCitation (RAG Sources)
**Features:**
- Source deduplication by file
- Relevance score bar
- Snippet preview on expand
- Page number display
- Click to open file

**Deduplication:**
```typescript
const uniqueSources = sources.reduce((acc, source) => {
  const existing = acc.find((s) => s.fileId === source.fileId);
  if (!existing || (source.score > existing.score)) {
    return [...acc.filter((s) => s.fileId !== source.fileId), source];
  }
  return acc;
}, []);
```

#### ToolExecutionIndicator (Tool Status)
**Features:**
- Running/success/error states
- Animated loading spinner
- Tool name formatting
- Arguments display
- Result preview
- Error messaging

**State colors:**
- Running: Blue (animated)
- Success: Green
- Error: Red

#### StreamingText (Animation)
**Features:**
- Character-by-character animation
- Configurable speed
- Cursor blink effect
- Completion callback
- 60 FPS smooth animation

**Implementation:**
```typescript
useEffect(() => {
  intervalRef.current = setInterval(() => {
    if (indexRef.current < text.length) {
      const nextIndex = Math.min(indexRef.current + speed, text.length);
      setDisplayedText(text.slice(0, nextIndex));
      indexRef.current = nextIndex;
    }
  }, 16); // ~60 FPS
}, [text, speed]);
```

---

### 6. Pages

#### /chat (General Chat)
- No specific agent
- No session initially
- Creates session on first message
- Basic chat interface

#### /chat/[sessionId] (Session Chat)
- Load existing session
- Display session title and metadata
- Rename/delete actions
- Back navigation

#### /agents/[agentId]/chat (Agent Chat)
- Load agent data
- Display agent info
- Agent-specific context (RAG, tools)
- Expandable info panel
- Settings link to agent edit

---

## 🔌 Integration Requirements

### Backend API Endpoints Needed

```
# Sessions
GET    /api/chat/sessions
POST   /api/chat/sessions
GET    /api/chat/sessions/:id
PATCH  /api/chat/sessions/:id
DELETE /api/chat/sessions/:id

# Messages
POST   /api/chat/messages
GET    /api/chat/messages/:id/stream  # SSE endpoint
POST   /api/chat/sessions/:id/messages/:messageId/regenerate
DELETE /api/chat/sessions/:id/messages/:messageId

# Agents
GET    /api/agents
GET    /api/agents/:id

# Files
POST   /api/folders/:id/files/upload-url
POST   /api/files/:id/confirm
```

### SSE Stream Format

```typescript
// Event format
data: {"type": "start"}

data: {"type": "content", "content": "Hello"}

data: {"type": "tool_call", "toolCall": {...}}

data: {"type": "tool_result", "toolCall": {...}}

data: {"type": "sources", "sources": [...]}

data: {"type": "done", "metadata": {"message": {...}}}

data: [DONE]
```

### Authentication Integration

**Replace mock auth in `src/lib/chat-api.ts`:**

```typescript
import { useAuth } from '@clerk/nextjs';

async function getAuthToken(): Promise<string> {
  const { getToken } = useAuth();
  const token = await getToken();
  if (!token) throw new Error('Not authenticated');
  return token;
}
```

**Add to pages:**
```typescript
import { useAuth } from '@clerk/nextjs';

export default function ChatPage() {
  const { isLoaded, isSignedIn } = useAuth();
  
  if (!isLoaded) return <Loading />;
  if (!isSignedIn) return <Redirect to="/login" />;
  
  // ... rest of component
}
```

---

## 🎨 Styling Integration

### Required Tailwind Plugins

Add to `package.json`:
```json
"dependencies": {
  "@tailwindcss/typography": "^0.5.10"
}
```

### Custom Styles

All custom styles in `src/app/globals.css`:
- Scrollbar styling
- Markdown content
- Animations
- Line clamp utilities

---

## 📦 Missing Dependencies

**Add to package.json:**
```bash
npm install @tailwindcss/typography
npm install prism-react-renderer
```

---

## 🐛 Known Issues & TODOs

### High Priority
1. **Auth Integration:** Replace mock token with Clerk
2. **File Upload:** Implement actual S3 upload with progress
3. **Error Boundaries:** Add React error boundaries
4. **Loading States:** Add skeleton screens for initial loads

### Medium Priority
1. **Message Search:** Add search functionality
2. **Export Chat:** Add export to PDF/MD
3. **Keyboard Shortcuts:** Add shortcuts panel
4. **Accessibility:** ARIA labels and keyboard navigation

### Low Priority
1. **Dark Mode:** Add theme toggle
2. **Voice Input:** Add speech-to-text
3. **Message Reactions:** Thumbs up/down
4. **Read Receipts:** Show when messages are read

---

## 🧪 Testing Checklist

### Unit Tests Needed
- [ ] Type definitions (compile-time)
- [ ] Store actions (Zustand)
- [ ] Hook logic (React Testing Library)
- [ ] Component rendering (Jest + RTL)

### Integration Tests Needed
- [ ] Chat flow (send → stream → receive)
- [ ] Session management
- [ ] File upload flow
- [ ] Error handling

### E2E Tests Needed
- [ ] Full chat conversation
- [ ] Multi-session switching
- [ ] Agent chat with RAG
- [ ] Mobile responsiveness

---

## 🚀 Deployment Notes

### Environment Variables
```env
NEXT_PUBLIC_API_URL=https://api.agentforge.com
NEXT_PUBLIC_WS_URL=wss://api.agentforge.com
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_...
```

### Build Commands
```bash
# Install dependencies
npm install

# Type check
npm run type-check

# Build
npm run build

# Start production server
npm run start
```

### Vercel Deployment
1. Connect GitHub repo
2. Set environment variables
3. Configure build settings:
   - Framework: Next.js
   - Build command: `npm run build`
   - Output directory: `.next`
4. Deploy

---

## 📊 Performance Considerations

### Optimizations Implemented
1. **Lazy Loading:** Pages use dynamic imports
2. **Memo Components:** Message bubbles are memoized
3. **Virtual Scrolling:** Consider for 1000+ messages
4. **Debounced Scroll:** Scroll handlers debounced
5. **State Persistence:** Only sessions, not all messages

### Future Optimizations
1. **React.lazy:** Code split components
2. **useMemo:** Expensive calculations
3. **useCallback:** Prevent re-renders
4. **Web Workers:** Heavy processing
5. **IndexedDB:** Local message cache

---

## 🔒 Security Considerations

### Current Implementation
1. **XSS Protection:** React escapes by default
2. **HTTPS Only:** API calls use HTTPS
3. **Token in Headers:** Not in URL
4. **File Validation:** Client-side checks

### Additional Needed
1. **CSP Headers:** Content Security Policy
2. **Rate Limiting:** Client-side throttling
3. **Input Sanitization:** Additional validation
4. **File Scanning:** Malware detection

---

## 📚 Additional Resources

### Documentation
- [Next.js 15 Docs](https://nextjs.org/docs)
- [Zustand Guide](https://docs.pmnd.rs/zustand)
- [Server-Sent Events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events)
- [React Markdown](https://github.com/remarkjs/react-markdown)

### Related Files
- Frontend Spec: `FRONTEND_SPEC.md`
- Task Breakdown: `TASKS.md`
- Backend Spec: `BACKEND_SPEC.md`

---

**Last Updated:** 2026-02-12
**Version:** 1.0
**Status:** ✅ Complete and ready for backend integration
