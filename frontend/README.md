# AgentForge - Frontend

Next.js 15 frontend for AgentForge platform.

## Tech Stack

- **Framework:** Next.js 15 (App Router)
- **Language:** TypeScript
- **Styling:** TailwindCSS + shadcn/ui
- **Auth:** Clerk
- **State Management:** Zustand
- **Data Fetching:** TanStack React Query
- **HTTP Client:** Axios
- **Icons:** Lucide React

## Project Structure

```
src/
├── app/                          # Next.js App Router pages
│   ├── (auth)/                   # Auth route group (no layout)
│   │   ├── login/page.tsx        # Login page
│   │   └── signup/page.tsx       # Signup page
│   ├── (app)/                    # Protected routes (with AppLayout)
│   │   ├── layout.tsx            # Auth check + AppLayout wrapper
│   │   ├── dashboard/page.tsx    # Dashboard
│   │   ├── chat/page.tsx         # General chat
│   │   ├── agents/page.tsx       # Agent list
│   │   ├── files/page.tsx        # File manager
│   │   ├── integrations/         # Integrations
│   │   └── settings/             # Settings
│   ├── onboarding/               # Onboarding flow
│   │   ├── welcome/page.tsx      # Step 1: Welcome
│   │   ├── workspace/page.tsx    # Step 2: Create workspace
│   │   └── agents/page.tsx       # Step 3: Choose agent
│   ├── layout.tsx                # Root layout
│   ├── page.tsx                  # Landing page
│   └── globals.css               # Global styles
├── components/                   # React components
│   ├── layout/                   # Layout components
│   │   ├── AppLayout.tsx         # Main app layout
│   │   ├── Sidebar.tsx           # Navigation sidebar
│   │   └── Header.tsx            # Top header
│   └── ui/                       # shadcn/ui components
│       ├── button.tsx
│       ├── input.tsx
│       ├── card.tsx
│       └── ...                   # Other UI components
├── lib/                          # Utilities & core logic
│   ├── api.ts                    # API client (axios + methods)
│   ├── auth.ts                   # Clerk auth helpers
│   ├── store.ts                  # Zustand stores
│   └── utils.ts                  # Utility functions
├── providers.tsx                 # Context providers wrapper
└── middleware.ts                 # Clerk auth middleware

```

## Getting Started

### 1. Install Dependencies

```bash
npm install
```

### 2. Environment Variables

Create `.env.local` file:

```bash
cp .env.example .env.local
```

Required variables:
- `NEXT_PUBLIC_API_URL` - Backend API URL (http://localhost:8000)
- `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` - Clerk publishable key
- `CLERK_SECRET_KEY` - Clerk secret key

### 3. Run Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

## Key Features

### Authentication (Clerk)

- Sign in/up flows handled by Clerk
- Protected routes via middleware
- User session management
- Auth helpers in `lib/auth.ts`

### State Management (Zustand)

Global stores in `lib/store.ts`:
- **UserStore:** User profile, plan, settings
- **WorkspaceStore:** Current workspace, workspace list
- **ChatStore:** Chat sessions, messages
- **UIStore:** Sidebar collapsed, theme, language
- **FileUploadStore:** Upload progress tracking

All stores persist to localStorage (except chat messages).

### API Integration

API client in `lib/api.ts`:
- Auto-includes Clerk auth token
- Streaming support for chat
- File upload with progress
- Organized by resource (workspace, agent, file, etc.)

Example usage:
```tsx
import { agentApi } from '@/lib/api';
import { useQuery } from '@tanstack/react-query';

const { data: agents } = useQuery({
  queryKey: ['agents'],
  queryFn: () => agentApi.list().then(res => res.data),
});
```

### Layouts

**AppLayout** (`components/layout/AppLayout.tsx`):
- Used for all authenticated pages
- Includes Sidebar + Header
- Auto-checks auth via middleware

**Route Groups:**
- `(auth)` - No layout, just auth pages
- `(app)` - Wrapped with AppLayout

### Styling

**TailwindCSS + shadcn/ui:**
- Design system colors in `tailwind.config.ts`
- Primary color: `#0ea5e9` (blue)
- Semantic colors: success, warning, error, info
- Responsive breakpoints: sm, md, lg, xl

**Component Library:**
All UI components from shadcn/ui in `components/ui/`

## Available Scripts

```bash
# Development
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Lint
npm run lint

# Type check
npm run type-check
```

## Key Pages

### Public Pages
- `/` - Landing page
- `/login` - Clerk sign in
- `/signup` - Clerk sign up
- `/pricing` - Pricing table

### Onboarding (Post-signup)
- `/onboarding/welcome` - Name + language selection
- `/onboarding/workspace` - Create first workspace
- `/onboarding/agents` - Choose first agent

### Main App (Authenticated)
- `/dashboard` - Overview, stats, recent chats
- `/chat` - General chat (no agent)
- `/agents` - Agent list + templates
- `/agents/new` - Create agent
- `/agents/[id]` - Agent details
- `/files` - File manager
- `/integrations` - Connected services
- `/settings` - User settings
- `/settings/billing` - Billing & subscription

## Environment Variables

See `.env.example` for full list.

**Required:**
- `NEXT_PUBLIC_API_URL`
- `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY`
- `CLERK_SECRET_KEY`

**Optional:**
- `NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY`
- `NEXT_PUBLIC_SENTRY_DSN`
- `NEXT_PUBLIC_POSTHOG_KEY`

## Development Tips

### Adding New Pages

1. Create page in `src/app/(app)/[page]/page.tsx`
2. Add route to sidebar in `components/layout/Sidebar.tsx`
3. Page auto-protected by middleware if under `(app)/`

### Adding New Components

```bash
# Add shadcn component
npx shadcn@latest add [component-name]

# Example
npx shadcn@latest add dropdown-menu
```

### API Calls

Use React Query for data fetching:

```tsx
const { data, isLoading, error } = useQuery({
  queryKey: ['key'],
  queryFn: () => api.get('/endpoint'),
});
```

For mutations:

```tsx
const mutation = useMutation({
  mutationFn: (data) => api.post('/endpoint', data),
  onSuccess: () => {
    queryClient.invalidateQueries(['key']);
  },
});
```

## Deployment

### Vercel (Recommended)

1. Connect GitHub repo to Vercel
2. Set environment variables
3. Deploy

### Manual Build

```bash
npm run build
npm start
```

## Next Steps

- [ ] Add remaining pages (integrations, settings)
- [ ] Implement file upload with drag-and-drop
- [ ] Add agent builder form
- [ ] Implement streaming chat with tool calls
- [ ] Add mobile responsive nav
- [ ] Add i18n with next-intl
- [ ] Add error boundaries
- [ ] Add loading states
- [ ] Add E2E tests

## License

Proprietary - AgentForge
