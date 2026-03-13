# AgentForge - Frontend Specification

**Version:** 1.0  
**Stack:** Next.js 15 (App Router), TypeScript, TailwindCSS, shadcn/ui  
**Date:** February 12, 2026

---

## 1. Page List

### 1.1 Public Pages (No Auth Required)

#### `/` - Landing Page
- **Purpose:** Marketing, value proposition, CTA to sign up
- **Key Components:** 
  - `Hero`
  - `FeatureGrid`
  - `AgentShowcase`
  - `PricingTable`
  - `Footer`
  - `CTAButton`
- **Auth Required:** No
- **Mobile:** Full responsive, mobile-first hero, stacked feature cards

#### `/pricing` - Pricing Page
- **Purpose:** Detailed plan comparison, upgrade CTA
- **Key Components:**
  - `PricingTable`
  - `PlanCard`
  - `FeatureComparison`
  - `FAQ`
  - `CTAButton`
- **Auth Required:** No
- **Mobile:** Cards stack vertically, horizontal scroll for comparison table

#### `/login` - Login Page
- **Purpose:** Clerk auth, redirect to /dashboard
- **Key Components:**
  - `ClerkSignIn` (from @clerk/nextjs)
  - `AuthLayout`
- **Auth Required:** No
- **Mobile:** Centered auth form, full-width on mobile

#### `/signup` - Signup Page
- **Purpose:** Clerk auth, onboarding flow
- **Key Components:**
  - `ClerkSignUp`
  - `AuthLayout`
- **Auth Required:** No
- **Mobile:** Same as login

#### `/about` - About Page
- **Purpose:** Team, mission, story
- **Key Components:**
  - `PageContainer`
  - `TeamSection`
  - `MissionStatement`
- **Auth Required:** No
- **Mobile:** Single column layout

### 1.2 Onboarding Pages (Auth Required)

#### `/onboarding/welcome` - Welcome Screen
- **Purpose:** Post-signup intro, name collection, language preference
- **Key Components:**
  - `OnboardingLayout`
  - `LanguageSelector`
  - `ProfileForm`
  - `ProgressIndicator`
- **Auth Required:** Yes
- **Mobile:** Full-screen overlay, centered content

#### `/onboarding/workspace` - Create First Workspace
- **Purpose:** Guide user to create workspace
- **Key Components:**
  - `OnboardingLayout`
  - `WorkspaceForm`
  - `ProgressIndicator`
- **Auth Required:** Yes
- **Mobile:** Full-screen, keyboard-friendly

#### `/onboarding/agents` - Choose First Agent
- **Purpose:** Select from pre-built agents to start
- **Key Components:**
  - `OnboardingLayout`
  - `AgentTemplateGrid`
  - `AgentTemplateCard`
  - `ProgressIndicator`
- **Auth Required:** Yes
- **Mobile:** Grid → single column, large tap targets

### 1.3 Main Application Pages (Auth Required)

#### `/dashboard` - Dashboard Home
- **Purpose:** Overview, recent chats, quick actions, usage stats
- **Key Components:**
  - `AppLayout` (with sidebar)
  - `WelcomeBanner`
  - `QuickStats`
  - `RecentChats`
  - `QuickActionGrid`
  - `UsageMeter`
- **Auth Required:** Yes
- **Mobile:** Hamburger menu, stacked stats, hide sidebar by default

#### `/chat` - General Chat (No Agent)
- **Purpose:** Free-form chat with Claude, no RAG
- **Key Components:**
  - `AppLayout`
  - `ChatContainer`
  - `MessageList`
  - `MessageBubble`
  - `ChatInput`
  - `FileUploadButton`
- **Auth Required:** Yes
- **Mobile:** Full-height chat, sticky input at bottom

#### `/chat/sessions/:sessionId` - Chat Session
- **Purpose:** Continue existing chat session
- **Key Components:**
  - Same as `/chat`
  - `ChatHeader` (with session title, rename option)
- **Auth Required:** Yes
- **Mobile:** Same as general chat

#### `/agents` - My Agents List
- **Purpose:** View, search, filter user's agents + pre-built templates
- **Key Components:**
  - `AppLayout`
  - `AgentGrid`
  - `AgentCard`
  - `SearchBar`
  - `FilterTabs` (My Agents / Templates / Public)
  - `CreateAgentButton`
- **Auth Required:** Yes
- **Mobile:** Grid → single column, floating create button

#### `/agents/templates` - Pre-built Agent Templates
- **Purpose:** Browse and activate pre-built agents
- **Key Components:**
  - `AppLayout`
  - `AgentTemplateGrid`
  - `AgentTemplateCard`
  - `CategoryFilter`
  - `SearchBar`
- **Auth Required:** Yes
- **Mobile:** Single column grid, category chips horizontal scroll

#### `/agents/new` - Create New Agent
- **Purpose:** Agent builder form
- **Key Components:**
  - `AppLayout`
  - `AgentBuilder`
  - `AvatarPicker`
  - `PromptEditor`
  - `FolderSelector`
  - `ToolSelector`
  - `IntegrationSelector`
  - `LanguageSelector`
  - `SaveButton`
- **Auth Required:** Yes
- **Mobile:** Scrollable form, fixed save button footer

#### `/agents/:agentId` - Agent Details
- **Purpose:** View agent config, edit, chat, analytics
- **Key Components:**
  - `AppLayout`
  - `AgentHeader`
  - `AgentTabs` (Overview / Edit / Chat / Analytics)
  - `AgentOverview`
  - `AgentStats`
  - `ChatContainer` (in Chat tab)
- **Auth Required:** Yes
- **Mobile:** Tabs scroll horizontally, stacked content

#### `/agents/:agentId/edit` - Edit Agent
- **Purpose:** Modify existing agent
- **Key Components:**
  - Same as `/agents/new`
  - Pre-filled `AgentBuilder`
- **Auth Required:** Yes
- **Mobile:** Same as create

#### `/agents/:agentId/chat` - Chat with Specific Agent
- **Purpose:** Dedicated chat interface with agent context
- **Key Components:**
  - `AppLayout`
  - `AgentChatHeader`
  - `ChatContainer`
  - `MessageList`
  - `MessageBubble`
  - `SourceCitation`
  - `ChatInput`
  - `ToolExecutionIndicator`
- **Auth Required:** Yes
- **Mobile:** Full-height chat, agent info in collapsible header

#### `/files` - File Manager
- **Purpose:** Browse folders, upload files, manage documents
- **Key Components:**
  - `AppLayout`
  - `FileExplorer`
  - `FolderTree`
  - `FileGrid`
  - `FileCard`
  - `FileUploader`
  - `BreadcrumbNav`
  - `FilePreviewModal`
- **Auth Required:** Yes
- **Mobile:** List view, bottom sheet for actions

#### `/files/folders/:folderId` - Folder View
- **Purpose:** View files within specific folder
- **Key Components:**
  - Same as `/files`
  - Filtered `FileGrid`
- **Auth Required:** Yes
- **Mobile:** Same as file manager

#### `/integrations` - Integrations Dashboard
- **Purpose:** View connected services, add new integrations
- **Key Components:**
  - `AppLayout`
  - `IntegrationGrid`
  - `IntegrationCard`
  - `AddIntegrationButton`
  - `IntegrationStatusBadge`
- **Auth Required:** Yes
- **Mobile:** Single column grid, large cards

#### `/integrations/new` - Add Integration
- **Purpose:** Integration wizard (OAuth flow or manual config)
- **Key Components:**
  - `AppLayout`
  - `IntegrationWizard`
  - `IntegrationTypeSelector`
  - `OAuthButton`
  - `ManualConfigForm`
  - `ConnectionTester`
- **Auth Required:** Yes
- **Mobile:** Wizard steps, one step visible at a time

#### `/integrations/:integrationId` - Integration Details
- **Purpose:** View integration config, test, revoke
- **Key Components:**
  - `AppLayout`
  - `IntegrationHeader`
  - `IntegrationInfo`
  - `ConnectedAgentsList`
  - `TestConnectionButton`
  - `RevokeButton`
  - `IntegrationLogs`
- **Auth Required:** Yes
- **Mobile:** Stacked sections, bottom sheet for actions

#### `/settings` - User Settings
- **Purpose:** Profile, language, notifications, billing
- **Key Components:**
  - `AppLayout`
  - `SettingsTabs` (Profile / Preferences / Billing / Security)
  - `ProfileForm`
  - `LanguageSelector`
  - `ThemeToggle`
  - `NotificationSettings`
  - `BillingPanel`
  - `UsageStats`
- **Auth Required:** Yes
- **Mobile:** Vertical tabs (stacked sections), scrollable

#### `/settings/billing` - Billing & Subscription
- **Purpose:** Current plan, usage, upgrade/downgrade, invoices
- **Key Components:**
  - `AppLayout`
  - `CurrentPlanCard`
  - `UsageMeter`
  - `UpgradePrompt`
  - `PricingComparison`
  - `InvoiceList`
  - `PaymentMethodCard`
- **Auth Required:** Yes
- **Mobile:** Stacked cards, sticky upgrade button

#### `/settings/api` - API Access (Pro+ only)
- **Purpose:** Generate API keys, view docs
- **Key Components:**
  - `AppLayout`
  - `APIKeyManager`
  - `APIKeyCard`
  - `GenerateKeyButton`
  - `APIDocumentation`
  - `CodeSnippet`
- **Auth Required:** Yes (Pro+)
- **Mobile:** Scrollable docs, copy buttons for snippets

#### `/workspace` - Workspace Settings
- **Purpose:** Manage workspace members (Team plan), rename, delete
- **Key Components:**
  - `AppLayout`
  - `WorkspaceHeader`
  - `WorkspaceForm`
  - `TeamMemberList`
  - `InviteMemberButton`
  - `MemberCard`
  - `RoleSelector`
  - `DangerZone`
- **Auth Required:** Yes
- **Mobile:** Stacked sections, modal for member invite

### 1.4 Error & Utility Pages

#### `/404` - Not Found
- **Purpose:** 404 error
- **Key Components:**
  - `ErrorLayout`
  - `ErrorMessage`
  - `BackButton`
- **Auth Required:** No
- **Mobile:** Centered content

#### `/500` - Server Error
- **Purpose:** 500 error
- **Key Components:**
  - Same as 404
- **Auth Required:** No
- **Mobile:** Same as 404

#### `/maintenance` - Maintenance Mode
- **Purpose:** Scheduled maintenance notice
- **Key Components:**
  - `MaintenanceBanner`
  - `Countdown`
- **Auth Required:** No
- **Mobile:** Centered, full-screen

---

## 2. Navigation Structure

### 2.1 Main Sidebar Navigation (Desktop)

```tsx
// Shown on all authenticated pages
const mainNavItems = [
  {
    section: "Main",
    items: [
      { icon: HomeIcon, label: "Dashboard", href: "/dashboard" },
      { icon: MessageSquareIcon, label: "Chat", href: "/chat" },
    ]
  },
  {
    section: "Workspace",
    items: [
      { icon: BotIcon, label: "My Agents", href: "/agents" },
      { icon: FolderIcon, label: "Files", href: "/files" },
      { icon: PlugIcon, label: "Integrations", href: "/integrations" },
    ]
  },
  {
    section: "Account",
    items: [
      { icon: SettingsIcon, label: "Settings", href: "/settings" },
      { icon: CreditCardIcon, label: "Billing", href: "/settings/billing" },
    ]
  }
];
```

**Features:**
- Collapsible sidebar (toggle button)
- Active state highlighting
- Badge for usage limits (e.g., "18/20 messages")
- User profile at bottom with dropdown (Logout, Switch workspace)

### 2.2 Header Components

```tsx
// Shown on all app pages
<Header>
  <BreadcrumbNav /> {/* /agents / PDF Analyzer */}
  <SearchBar /> {/* Global search: agents, files, chats */}
  <NotificationBell /> {/* Usage alerts, integration status */}
  <LanguageToggle /> {/* EN / HI */}
  <UserMenu /> {/* Profile, Settings, Logout */}
</Header>
```

### 2.3 Mobile Navigation

- **Bottom Tab Bar** (on mobile):
  ```tsx
  <BottomNav>
    <Tab icon={HomeIcon} label="Home" href="/dashboard" />
    <Tab icon={MessageSquareIcon} label="Chat" href="/chat" />
    <Tab icon={BotIcon} label="Agents" href="/agents" />
    <Tab icon={MenuIcon} label="More" /> {/* Opens drawer */}
  </BottomNav>
  ```

- **Hamburger Menu** (top-left):
  - Opens drawer with full nav items
  - User profile at top
  - Sign out button

### 2.4 Breadcrumbs

```tsx
// Example: /agents/:agentId/chat
<Breadcrumb>
  <BreadcrumbItem href="/agents">Agents</BreadcrumbItem>
  <BreadcrumbItem href="/agents/abc123">PDF Analyzer</BreadcrumbItem>
  <BreadcrumbItem current>Chat</BreadcrumbItem>
</Breadcrumb>
```

**Show on:**
- Agent details/edit/chat pages
- File folder navigation
- Integration details
- Settings sub-pages

---

## 3. Component Library

### 3.1 Layout Components

#### `AppLayout`
**Purpose:** Main app shell with sidebar + header

```tsx
interface AppLayoutProps {
  children: React.ReactNode;
  showSidebar?: boolean; // default: true
  sidebarCollapsed?: boolean;
  breadcrumb?: React.ReactNode;
}

// Usage
<AppLayout breadcrumb={<Breadcrumb>...</Breadcrumb>}>
  <PageContent />
</AppLayout>
```

#### `PageContainer`
**Purpose:** Standard page wrapper with max-width and padding

```tsx
interface PageContainerProps {
  children: React.ReactNode;
  maxWidth?: 'sm' | 'md' | 'lg' | 'xl' | 'full'; // default: 'xl'
  className?: string;
}
```

#### `Sidebar`
**Purpose:** Navigation sidebar

```tsx
interface SidebarProps {
  collapsed?: boolean;
  onToggle?: () => void;
  items: NavItem[];
  user: {
    name: string;
    email: string;
    avatar?: string;
  };
}

interface NavItem {
  icon: React.ComponentType;
  label: string;
  href: string;
  badge?: string | number;
  section?: string;
}
```

**Variants:**
- `default` - full width (240px)
- `collapsed` - icons only (64px)

#### `Header`
**Purpose:** Top header with breadcrumb, search, user menu

```tsx
interface HeaderProps {
  breadcrumb?: React.ReactNode;
  showSearch?: boolean;
  showLanguageToggle?: boolean;
}
```

#### `MobileNav`
**Purpose:** Bottom tab navigation for mobile

```tsx
interface MobileNavProps {
  activeTab: string;
}
```

#### `OnboardingLayout`
**Purpose:** Centered layout for onboarding flow

```tsx
interface OnboardingLayoutProps {
  children: React.ReactNode;
  currentStep: number;
  totalSteps: number;
  onBack?: () => void;
}
```

#### `ErrorLayout`
**Purpose:** Error page layout

```tsx
interface ErrorLayoutProps {
  errorCode: 404 | 500;
  title: string;
  description?: string;
  action?: React.ReactNode;
}
```

---

### 3.2 Form Components

#### `Input`
**Purpose:** Text input with label and error state

```tsx
interface InputProps {
  label?: string;
  type?: 'text' | 'email' | 'password' | 'number' | 'url';
  placeholder?: string;
  value: string;
  onChange: (value: string) => void;
  error?: string;
  helperText?: string;
  required?: boolean;
  disabled?: boolean;
  icon?: React.ReactNode; // prefix icon
  maxLength?: number;
}

// Usage
<Input
  label="Agent Name"
  placeholder="My Finance Assistant"
  value={name}
  onChange={setName}
  error={errors.name}
  required
/>
```

#### `TextArea`
**Purpose:** Multi-line text input

```tsx
interface TextAreaProps extends Omit<InputProps, 'type'> {
  rows?: number; // default: 4
  maxRows?: number; // auto-expand
  resize?: boolean; // default: true
}

// Usage
<TextArea
  label="System Prompt"
  placeholder="You are a helpful assistant..."
  value={prompt}
  onChange={setPrompt}
  rows={6}
  helperText="Define your agent's personality and instructions"
/>
```

#### `Select`
**Purpose:** Dropdown select

```tsx
interface SelectProps {
  label?: string;
  options: Array<{ value: string; label: string; icon?: React.ReactNode }>;
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  error?: string;
  disabled?: boolean;
  searchable?: boolean; // Enable search for long lists
}

// Usage
<Select
  label="Language"
  options={[
    { value: 'en', label: 'English' },
    { value: 'hi', label: 'हिंदी' },
  ]}
  value={language}
  onChange={setLanguage}
/>
```

#### `MultiSelect`
**Purpose:** Multi-select dropdown with tags

```tsx
interface MultiSelectProps {
  label?: string;
  options: Array<{ value: string; label: string; icon?: React.ReactNode }>;
  value: string[];
  onChange: (values: string[]) => void;
  placeholder?: string;
  error?: string;
  maxItems?: number; // Limit selection
}

// Usage
<MultiSelect
  label="Folders"
  options={folders.map(f => ({ value: f.id, label: f.name }))}
  value={selectedFolders}
  onChange={setSelectedFolders}
  placeholder="Select folders this agent can access"
/>
```

#### `Checkbox`
**Purpose:** Single checkbox with label

```tsx
interface CheckboxProps {
  label: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
  disabled?: boolean;
  helperText?: string;
}
```

#### `Switch`
**Purpose:** Toggle switch

```tsx
interface SwitchProps {
  label?: string;
  checked: boolean;
  onChange: (checked: boolean) => void;
  disabled?: boolean;
  size?: 'sm' | 'md' | 'lg';
}

// Usage
<Switch
  label="Enable web search"
  checked={webSearchEnabled}
  onChange={setWebSearchEnabled}
/>
```

#### `RadioGroup`
**Purpose:** Radio button group

```tsx
interface RadioGroupProps {
  label?: string;
  options: Array<{ value: string; label: string; description?: string }>;
  value: string;
  onChange: (value: string) => void;
  layout?: 'vertical' | 'horizontal';
}
```

#### `FileUpload`
**Purpose:** File upload with drag-and-drop

```tsx
interface FileUploadProps {
  onUpload: (files: File[]) => void;
  accept?: string; // e.g., '.pdf,.docx'
  maxSize?: number; // in bytes
  maxFiles?: number;
  multiple?: boolean;
  disabled?: boolean;
  currentFiles?: Array<{ name: string; size: number; url?: string }>;
}

// Variants:
// - 'dropzone' - drag-and-drop area
// - 'button' - simple button
// - 'inline' - inline with chat input

// Usage
<FileUpload
  accept=".pdf,.docx,.txt"
  maxSize={10 * 1024 * 1024} // 10MB
  onUpload={handleUpload}
  multiple
/>
```

#### `AvatarPicker`
**Purpose:** Emoji or image picker for agent avatar

```tsx
interface AvatarPickerProps {
  value: string; // emoji or image URL
  onChange: (value: string) => void;
  type: 'emoji' | 'image' | 'both';
}

// Usage
<AvatarPicker
  value={avatar}
  onChange={setAvatar}
  type="both"
/>
```

#### `Button`
**Purpose:** Standard button component

```tsx
interface ButtonProps {
  children: React.ReactNode;
  onClick?: () => void;
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger';
  size?: 'xs' | 'sm' | 'md' | 'lg';
  disabled?: boolean;
  loading?: boolean;
  icon?: React.ReactNode;
  iconPosition?: 'left' | 'right';
  fullWidth?: boolean;
  type?: 'button' | 'submit' | 'reset';
}

// Usage
<Button variant="primary" onClick={handleSave} loading={saving}>
  Save Agent
</Button>
```

---

### 3.3 Display Components

#### `Card`
**Purpose:** Generic card container

```tsx
interface CardProps {
  children: React.ReactNode;
  title?: string;
  subtitle?: string;
  headerAction?: React.ReactNode;
  footer?: React.ReactNode;
  onClick?: () => void; // Makes card clickable
  hoverable?: boolean;
  className?: string;
}

// Usage
<Card title="PDF Analyzer" subtitle="Analyze and extract data from PDFs">
  <CardContent />
</Card>
```

#### `Table`
**Purpose:** Data table with sorting, pagination

```tsx
interface TableProps<T> {
  columns: Array<{
    key: string;
    header: string;
    render?: (row: T) => React.ReactNode;
    sortable?: boolean;
  }>;
  data: T[];
  onRowClick?: (row: T) => void;
  pagination?: {
    page: number;
    pageSize: number;
    total: number;
    onPageChange: (page: number) => void;
  };
  loading?: boolean;
  emptyState?: React.ReactNode;
}

// Usage
<Table
  columns={[
    { key: 'name', header: 'File Name', sortable: true },
    { key: 'size', header: 'Size', render: (row) => formatBytes(row.size) },
    { key: 'created', header: 'Created', sortable: true },
  ]}
  data={files}
  onRowClick={(file) => openPreview(file)}
/>
```

#### `Avatar`
**Purpose:** User/agent avatar

```tsx
interface AvatarProps {
  src?: string; // Image URL or emoji
  alt?: string;
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl';
  fallback?: string; // Initials
  online?: boolean; // Show online indicator
}
```

#### `Badge`
**Purpose:** Status badge or label

```tsx
interface BadgeProps {
  children: React.ReactNode;
  variant?: 'default' | 'success' | 'warning' | 'error' | 'info';
  size?: 'sm' | 'md';
  icon?: React.ReactNode;
}

// Usage
<Badge variant="success">Active</Badge>
<Badge variant="warning">19/20 messages</Badge>
```

#### `Tag`
**Purpose:** Removable tag (for multi-select, etc.)

```tsx
interface TagProps {
  label: string;
  onRemove?: () => void;
  variant?: 'default' | 'primary';
  size?: 'sm' | 'md';
}
```

#### `Tooltip`
**Purpose:** Hover tooltip

```tsx
interface TooltipProps {
  content: React.ReactNode;
  children: React.ReactNode;
  position?: 'top' | 'bottom' | 'left' | 'right';
  delay?: number;
}

// Usage
<Tooltip content="This agent analyzes PDF documents">
  <InfoIcon />
</Tooltip>
```

#### `Modal`
**Purpose:** Modal dialog

```tsx
interface ModalProps {
  open: boolean;
  onClose: () => void;
  title?: string;
  children: React.ReactNode;
  footer?: React.ReactNode;
  size?: 'sm' | 'md' | 'lg' | 'xl' | 'full';
  closeOnOverlayClick?: boolean;
}

// Usage
<Modal
  open={showDeleteConfirm}
  onClose={() => setShowDeleteConfirm(false)}
  title="Delete Agent?"
  footer={
    <>
      <Button variant="ghost" onClick={() => setShowDeleteConfirm(false)}>
        Cancel
      </Button>
      <Button variant="danger" onClick={handleDelete}>
        Delete
      </Button>
    </>
  }
>
  <p>This action cannot be undone.</p>
</Modal>
```

#### `Drawer`
**Purpose:** Side drawer (for mobile menu, file preview, etc.)

```tsx
interface DrawerProps {
  open: boolean;
  onClose: () => void;
  side?: 'left' | 'right';
  children: React.ReactNode;
  title?: string;
  width?: string; // default: '320px'
}
```

#### `Tabs`
**Purpose:** Tab navigation

```tsx
interface TabsProps {
  tabs: Array<{ id: string; label: string; icon?: React.ReactNode; disabled?: boolean }>;
  activeTab: string;
  onChange: (tabId: string) => void;
  variant?: 'default' | 'pills' | 'underline';
}

// Usage
<Tabs
  tabs={[
    { id: 'overview', label: 'Overview' },
    { id: 'edit', label: 'Edit' },
    { id: 'chat', label: 'Chat' },
  ]}
  activeTab={activeTab}
  onChange={setActiveTab}
/>
```

#### `Accordion`
**Purpose:** Collapsible sections

```tsx
interface AccordionProps {
  items: Array<{
    id: string;
    title: React.ReactNode;
    content: React.ReactNode;
  }>;
  defaultOpen?: string[]; // IDs of open items
  allowMultiple?: boolean;
}
```

#### `EmptyState`
**Purpose:** Empty state placeholder

```tsx
interface EmptyStateProps {
  icon?: React.ReactNode;
  title: string;
  description?: string;
  action?: React.ReactNode;
}

// Usage
<EmptyState
  icon={<BotIcon size={48} />}
  title="No agents yet"
  description="Create your first agent to get started"
  action={<Button onClick={createAgent}>Create Agent</Button>}
/>
```

#### `LoadingSpinner`
**Purpose:** Loading indicator

```tsx
interface LoadingSpinnerProps {
  size?: 'xs' | 'sm' | 'md' | 'lg';
  text?: string;
  fullScreen?: boolean; // Center on screen
}
```

#### `ProgressBar`
**Purpose:** Progress indicator

```tsx
interface ProgressBarProps {
  value: number; // 0-100
  max?: number;
  label?: string;
  showValue?: boolean;
  variant?: 'default' | 'success' | 'warning' | 'error';
}

// Usage
<ProgressBar
  value={18}
  max={20}
  label="Messages today"
  showValue
  variant={18 >= 18 ? 'warning' : 'default'}
/>
```

#### `SearchBar`
**Purpose:** Global search input

```tsx
interface SearchBarProps {
  placeholder?: string;
  onSearch: (query: string) => void;
  suggestions?: Array<{ type: 'agent' | 'file' | 'chat'; id: string; label: string }>;
  loading?: boolean;
}
```

#### `BreadcrumbNav`
**Purpose:** Breadcrumb navigation

```tsx
interface BreadcrumbNavProps {
  items: Array<{ label: string; href?: string }>;
}
```

#### `Skeleton`
**Purpose:** Loading skeleton

```tsx
interface SkeletonProps {
  variant?: 'text' | 'circular' | 'rectangular';
  width?: string | number;
  height?: string | number;
  count?: number; // Repeat skeleton
}

// Usage
<Skeleton variant="text" count={3} />
<Skeleton variant="rectangular" width="100%" height={200} />
```

---

### 3.4 Chat Components

#### `ChatContainer`
**Purpose:** Main chat UI wrapper

```tsx
interface ChatContainerProps {
  sessionId?: string; // null for new chat
  agentId?: string; // null for general chat
  agent?: {
    id: string;
    name: string;
    avatar: string;
  };
}

// Manages:
// - Message history
// - Streaming responses
// - File uploads
// - Tool execution display

// Usage
<ChatContainer agentId="abc123" />
```

#### `MessageList`
**Purpose:** Scrollable message list with auto-scroll

```tsx
interface MessageListProps {
  messages: Message[];
  loading?: boolean;
  onLoadMore?: () => void; // Infinite scroll for history
}

interface Message {
  id: string;
  role: 'user' | 'assistant' | 'tool';
  content: string;
  timestamp: Date;
  toolCalls?: ToolCall[];
  sources?: Source[];
  streaming?: boolean;
}
```

#### `MessageBubble`
**Purpose:** Individual message bubble

```tsx
interface MessageBubbleProps {
  message: Message;
  showAvatar?: boolean;
  showTimestamp?: boolean;
}

// Variants by role:
// - 'user' - right-aligned, blue bg
// - 'assistant' - left-aligned, gray bg, agent avatar
// - 'tool' - left-aligned, yellow bg, tool icon

// Features:
// - Markdown rendering (code blocks, lists, bold, etc.)
// - Copy button
// - Regenerate button (for assistant messages)
// - Tool execution display
// - Source citations
```

#### `ChatInput`
**Purpose:** Message input with file upload, voice input (future)

```tsx
interface ChatInputProps {
  onSend: (message: string, files?: File[]) => void;
  disabled?: boolean;
  placeholder?: string;
  allowFileUpload?: boolean;
  maxFiles?: number;
  loading?: boolean; // Show loading state while processing
}

// Features:
// - Auto-resize textarea
// - Shift+Enter for newline, Enter to send
// - File attachment button
// - Send button
// - Character count (if limit)
// - Mic button (future: voice input)
```

#### `SourceCitation`
**Purpose:** Show RAG sources in message

```tsx
interface SourceCitationProps {
  sources: Array<{
    id: string;
    fileName: string;
    snippet: string;
    page?: number;
    score?: number; // Relevance score
  }>;
  onSourceClick?: (sourceId: string) => void;
}

// Usage (in MessageBubble)
<MessageBubble>
  <p>{content}</p>
  <SourceCitation sources={message.sources} />
</MessageBubble>
```

#### `ToolExecutionIndicator`
**Purpose:** Show tool being executed

```tsx
interface ToolExecutionIndicatorProps {
  tool: {
    name: string;
    status: 'running' | 'success' | 'error';
    result?: string;
    error?: string;
  };
}

// Example display:
// 🔍 Searching calendar events... (running)
// ✅ Found 3 events (success)
// ❌ Failed: Invalid date format (error)
```

#### `ChatHeader`
**Purpose:** Header above chat (session title, agent info)

```tsx
interface ChatHeaderProps {
  title?: string; // Session title
  agent?: {
    name: string;
    avatar: string;
    description?: string;
  };
  onTitleChange?: (newTitle: string) => void;
  actions?: React.ReactNode; // Share, Delete, etc.
}
```

#### `TypingIndicator`
**Purpose:** Show "agent is typing..." animation

```tsx
interface TypingIndicatorProps {
  agentName?: string;
}

// Simple animated dots
```

---

### 3.5 Agent Components

#### `AgentCard`
**Purpose:** Agent preview card (in grid)

```tsx
interface AgentCardProps {
  agent: {
    id: string;
    name: string;
    avatar: string;
    description?: string;
    isTemplate?: boolean;
    isPublic?: boolean;
    messageCount?: number;
    lastUsed?: Date;
  };
  onClick?: () => void;
  actions?: React.ReactNode; // Edit, Delete buttons
}

// Usage
<AgentCard
  agent={agent}
  onClick={() => router.push(`/agents/${agent.id}`)}
  actions={
    <>
      <IconButton icon={<EditIcon />} onClick={handleEdit} />
      <IconButton icon={<TrashIcon />} onClick={handleDelete} />
    </>
  }
/>
```

#### `AgentTemplateCard`
**Purpose:** Pre-built agent template card

```tsx
interface AgentTemplateCardProps {
  template: {
    id: string;
    name: string;
    avatar: string;
    description: string;
    category: string;
    tools: string[];
    isPro?: boolean; // Requires Pro plan
  };
  onActivate: () => void;
  activated?: boolean;
}

// Shows:
// - Template info
// - Tools included
// - "Activate" or "Activated ✓" button
// - Pro badge if needed
```

#### `AgentBuilder`
**Purpose:** Agent creation/edit form

```tsx
interface AgentBuilderProps {
  agent?: Agent; // null for new agent
  onSave: (agent: AgentConfig) => void;
  onCancel: () => void;
}

interface AgentConfig {
  name: string;
  avatar: string;
  systemPrompt: string;
  language: string;
  folderIds: string[];
  toolIds: string[];
  integrationIds: string[];
}

// Sections:
// 1. Basic Info (name, avatar)
// 2. System Prompt (textarea with examples)
// 3. Knowledge (folder selector)
// 4. Tools (checkboxes with descriptions)
// 5. Integrations (multi-select connected integrations)
// 6. Language preference
```

#### `ToolSelector`
**Purpose:** Select tools for agent

```tsx
interface ToolSelectorProps {
  availableTools: Tool[];
  selectedToolIds: string[];
  onChange: (toolIds: string[]) => void;
  disabled?: boolean;
}

interface Tool {
  id: string;
  name: string;
  description: string;
  icon: React.ReactNode;
  requiresPro?: boolean;
  requiresIntegration?: string; // e.g., 'google_calendar'
}

// Displays:
// - Grid of tool cards
// - Checkbox + tool info
// - Disabled state if missing integration
// - Pro badge if needed
```

#### `FolderSelector`
**Purpose:** Select folders for agent RAG access

```tsx
interface FolderSelectorProps {
  folders: Folder[];
  selectedFolderIds: string[];
  onChange: (folderIds: string[]) => void;
}

interface Folder {
  id: string;
  name: string;
  fileCount: number;
  path: string; // Breadcrumb path
}

// Displays:
// - Tree structure or flat list
// - Checkboxes
// - File count per folder
```

#### `AgentStats`
**Purpose:** Show agent usage stats

```tsx
interface AgentStatsProps {
  agentId: string;
  stats: {
    totalMessages: number;
    totalChats: number;
    avgResponseTime: number;
    lastUsed: Date;
    topTools?: Array<{ name: string; count: number }>;
  };
}

// Displays:
// - Key metrics in cards
// - Chart of usage over time (future)
// - Most-used tools
```

---

### 3.6 Integration Components

#### `IntegrationCard`
**Purpose:** Integration display card

```tsx
interface IntegrationCardProps {
  integration: {
    id: string;
    type: string; // 'google_calendar', 'postgresql', etc.
    name: string;
    status: 'active' | 'error' | 'pending';
    connectedAt: Date;
    lastUsed?: Date;
    agentCount?: number; // Number of agents using this
  };
  onClick?: () => void;
  actions?: React.ReactNode;
}

// Shows:
// - Integration icon
// - Name + type
// - Status badge
// - Connected date
// - Agent count
// - Test/Revoke buttons
```

#### `OAuthButton`
**Purpose:** Trigger OAuth flow

```tsx
interface OAuthButtonProps {
  provider: 'google' | 'notion' | 'slack';
  scopes: string[];
  onSuccess: (tokens: OAuthTokens) => void;
  onError: (error: Error) => void;
}

// Usage
<OAuthButton
  provider="google"
  scopes={['calendar.readonly', 'calendar.events']}
  onSuccess={handleGoogleConnect}
/>
```

#### `IntegrationWizard`
**Purpose:** Multi-step integration setup

```tsx
interface IntegrationWizardProps {
  type: string;
  onComplete: (integration: Integration) => void;
  onCancel: () => void;
}

// Steps vary by type:
// OAuth: Connect → Grant permissions → Test → Done
// Manual: Enter config → Test connection → Save → Done
```

#### `ConnectionTester`
**Purpose:** Test integration connection

```tsx
interface ConnectionTesterProps {
  integration: Integration;
  onTest: () => Promise<TestResult>;
}

interface TestResult {
  success: boolean;
  message: string;
  details?: any;
}

// Shows:
// - "Test Connection" button
// - Loading state
// - Success/error message
```

#### `IntegrationStatusBadge`
**Purpose:** Show integration status

```tsx
interface IntegrationStatusBadgeProps {
  status: 'active' | 'error' | 'pending' | 'revoked';
}

// Variants:
// - 'active' - green, "Connected"
// - 'error' - red, "Error"
// - 'pending' - yellow, "Pending"
// - 'revoked' - gray, "Revoked"
```

---

### 3.7 File Components

#### `FileExplorer`
**Purpose:** File browser with tree view

```tsx
interface FileExplorerProps {
  folders: Folder[];
  files: File[];
  currentFolderId?: string;
  onFolderClick: (folderId: string) => void;
  onFileClick: (fileId: string) => void;
  onUpload: (folderId: string, files: File[]) => void;
}
```

#### `FolderTree`
**Purpose:** Hierarchical folder navigation

```tsx
interface FolderTreeProps {
  folders: Folder[];
  activeFolderId?: string;
  onSelect: (folderId: string) => void;
  onCreateFolder?: (parentId: string) => void;
  onRenameFolder?: (folderId: string, newName: string) => void;
  onDeleteFolder?: (folderId: string) => void;
}
```

#### `FileGrid`
**Purpose:** Grid of file cards

```tsx
interface FileGridProps {
  files: File[];
  view?: 'grid' | 'list';
  onFileClick: (file: File) => void;
  onFileDelete?: (fileId: string) => void;
  selection?: {
    selectedIds: string[];
    onSelectionChange: (ids: string[]) => void;
  };
}
```

#### `FileCard`
**Purpose:** Individual file preview card

```tsx
interface FileCardProps {
  file: {
    id: string;
    name: string;
    type: string;
    size: number;
    thumbnailUrl?: string;
    createdAt: Date;
    vectorStatus: 'pending' | 'processing' | 'ready' | 'error';
  };
  onClick?: () => void;
  selected?: boolean;
  actions?: React.ReactNode;
}

// Shows:
// - File icon or thumbnail
// - File name (truncated)
// - File size
// - Vector status badge
// - Context menu (Download, Delete, etc.)
```

#### `FilePreviewModal`
**Purpose:** Preview file in modal

```tsx
interface FilePreviewModalProps {
  file: File;
  open: boolean;
  onClose: () => void;
}

// Supports:
// - PDF preview (embedded viewer)
// - Text files (syntax highlighting)
// - Images
// - CSV/Excel (table preview)
// - Download button
```

#### `FileUploader`
**Purpose:** Drag-and-drop file upload zone

```tsx
interface FileUploaderProps {
  folderId: string;
  onUpload: (files: File[]) => void;
  accept?: string;
  maxSize?: number;
  maxFiles?: number;
}

// Features:
// - Drag and drop
// - Click to browse
// - Upload progress
// - Multiple file support
// - File validation
```

---

### 3.8 Utility Components

#### `LanguageToggle`
**Purpose:** Switch between EN/HI

```tsx
interface LanguageToggleProps {
  value: string;
  onChange: (lang: string) => void;
  languages: Array<{ code: string; label: string }>;
}

// Usage
<LanguageToggle
  value={userLang}
  onChange={setUserLang}
  languages={[
    { code: 'en', label: 'English' },
    { code: 'hi', label: 'हिंदी' },
  ]}
/>
```

#### `UsageMeter`
**Purpose:** Show usage vs. limit

```tsx
interface UsageMeterProps {
  current: number;
  limit: number;
  label: string;
  resetDate?: Date; // When limit resets
  upgradePrompt?: boolean; // Show upgrade CTA if near limit
}

// Usage
<UsageMeter
  current={18}
  limit={20}
  label="Messages today"
  resetDate={tomorrow}
  upgradePrompt={true}
/>
```

#### `PricingTable`
**Purpose:** Pricing comparison table

```tsx
interface PricingTableProps {
  plans: Plan[];
  currentPlan?: string;
  onSelectPlan: (planId: string) => void;
}

interface Plan {
  id: string;
  name: string;
  price: number;
  currency: string;
  interval: 'month' | 'year';
  features: Array<{ name: string; included: boolean | string }>;
  popular?: boolean;
}
```

#### `PlanCard`
**Purpose:** Individual pricing plan card

```tsx
interface PlanCardProps {
  plan: Plan;
  current?: boolean;
  popular?: boolean;
  onSelect: () => void;
}
```

#### `NotificationBell`
**Purpose:** Notification icon with badge

```tsx
interface NotificationBellProps {
  count?: number;
  notifications: Notification[];
  onNotificationClick: (id: string) => void;
  onMarkAllRead: () => void;
}

interface Notification {
  id: string;
  title: string;
  message: string;
  timestamp: Date;
  read: boolean;
  type: 'info' | 'warning' | 'error' | 'success';
  actionUrl?: string;
}
```

#### `UserMenu`
**Purpose:** User dropdown menu

```tsx
interface UserMenuProps {
  user: {
    name: string;
    email: string;
    avatar?: string;
    plan: string;
  };
  onLogout: () => void;
}

// Menu items:
// - Profile
// - Settings
// - Billing
// - Help & Docs
// - Logout
```

#### `ProgressIndicator`
**Purpose:** Multi-step progress indicator (onboarding)

```tsx
interface ProgressIndicatorProps {
  currentStep: number;
  totalSteps: number;
  steps?: Array<{ label: string; completed?: boolean }>;
}
```

#### `CodeSnippet`
**Purpose:** Code block with copy button

```tsx
interface CodeSnippetProps {
  code: string;
  language?: string;
  showLineNumbers?: boolean;
  filename?: string;
}

// Usage
<CodeSnippet
  language="python"
  code={apiExample}
  filename="example.py"
/>
```

#### `FeatureComparison`
**Purpose:** Feature comparison table (pricing page)

```tsx
interface FeatureComparisonProps {
  features: Array<{
    name: string;
    plans: Record<string, boolean | string>;
  }>;
  plans: string[]; // Plan IDs
}
```

#### `DangerZone`
**Purpose:** Dangerous actions section (delete account, etc.)

```tsx
interface DangerZoneProps {
  title?: string;
  actions: Array<{
    label: string;
    description: string;
    buttonText: string;
    onConfirm: () => void;
  }>;
}

// Usage
<DangerZone
  actions={[
    {
      label: 'Delete Workspace',
      description: 'Permanently delete this workspace and all data',
      buttonText: 'Delete',
      onConfirm: handleDeleteWorkspace,
    },
  ]}
/>
```

---

## 4. Design System

### 4.1 Color Palette

```tsx
// Tailwind config
const colors = {
  // Brand
  primary: {
    50: '#f0f9ff',
    100: '#e0f2fe',
    200: '#bae6fd',
    300: '#7dd3fc',
    400: '#38bdf8',
    500: '#0ea5e9', // Main brand blue
    600: '#0284c7',
    700: '#0369a1',
    800: '#075985',
    900: '#0c4a6e',
  },
  
  // Neutrals
  gray: {
    50: '#f9fafb',
    100: '#f3f4f6',
    200: '#e5e7eb',
    300: '#d1d5db',
    400: '#9ca3af',
    500: '#6b7280',
    600: '#4b5563',
    700: '#374151',
    800: '#1f2937',
    900: '#111827',
    950: '#030712',
  },
  
  // Semantic
  success: {
    50: '#f0fdf4',
    500: '#22c55e',
    600: '#16a34a',
    700: '#15803d',
  },
  warning: {
    50: '#fffbeb',
    500: '#f59e0b',
    600: '#d97706',
    700: '#b45309',
  },
  error: {
    50: '#fef2f2',
    500: '#ef4444',
    600: '#dc2626',
    700: '#b91c1c',
  },
  info: {
    50: '#eff6ff',
    500: '#3b82f6',
    600: '#2563eb',
    700: '#1d4ed8',
  },
};

// Usage in components
<div className="bg-primary-500 text-white">Button</div>
<div className="bg-gray-100 text-gray-900">Card</div>
<Badge variant="success" className="bg-success-500" />
```

### 4.2 Typography

```tsx
// Font families
const fonts = {
  sans: ['Inter', 'system-ui', 'sans-serif'],
  mono: ['JetBrains Mono', 'Courier New', 'monospace'],
};

// Type scale (Tailwind classes)
const typography = {
  // Headings
  h1: 'text-4xl font-bold tracking-tight',        // 36px
  h2: 'text-3xl font-bold tracking-tight',        // 30px
  h3: 'text-2xl font-semibold tracking-tight',    // 24px
  h4: 'text-xl font-semibold',                    // 20px
  h5: 'text-lg font-semibold',                    // 18px
  h6: 'text-base font-semibold',                  // 16px
  
  // Body
  body: 'text-base',                              // 16px
  bodySmall: 'text-sm',                           // 14px
  caption: 'text-xs',                             // 12px
  
  // Special
  code: 'font-mono text-sm',
  label: 'text-sm font-medium',
  
  // Mobile overrides
  h1Mobile: 'text-3xl',
  h2Mobile: 'text-2xl',
  h3Mobile: 'text-xl',
};

// Usage
<h1 className="text-4xl md:text-4xl font-bold">Dashboard</h1>
<p className="text-base text-gray-600">Body text</p>
<span className="text-sm font-medium text-gray-700">Label</span>
```

### 4.3 Spacing System

```tsx
// Tailwind spacing scale (rem)
const spacing = {
  0: '0',
  1: '0.25rem',   // 4px
  2: '0.5rem',    // 8px
  3: '0.75rem',   // 12px
  4: '1rem',      // 16px
  5: '1.25rem',   // 20px
  6: '1.5rem',    // 24px
  8: '2rem',      // 32px
  10: '2.5rem',   // 40px
  12: '3rem',     // 48px
  16: '4rem',     // 64px
  20: '5rem',     // 80px
  24: '6rem',     // 96px
};

// Component padding standards
const componentPadding = {
  card: 'p-6',              // 24px
  cardMobile: 'p-4',        // 16px
  input: 'px-4 py-2',       // 16px horizontal, 8px vertical
  button: 'px-6 py-2.5',    // 24px horizontal, 10px vertical
  buttonSmall: 'px-4 py-1.5',
  modal: 'p-6',
  page: 'p-6 md:p-8',       // 24px mobile, 32px desktop
};

// Gap standards
const gaps = {
  gridSmall: 'gap-4',       // 16px
  gridMedium: 'gap-6',      // 24px
  gridLarge: 'gap-8',       // 32px
  stack: 'space-y-4',       // 16px vertical stack
};
```

### 4.4 Shadows

```tsx
const shadows = {
  sm: 'shadow-sm',      // Small elevation
  md: 'shadow-md',      // Card elevation
  lg: 'shadow-lg',      // Modal, dropdown
  xl: 'shadow-xl',      // Large modal
  '2xl': 'shadow-2xl',  // Overlay
  none: 'shadow-none',
  
  // Custom shadows
  card: 'shadow-sm hover:shadow-md transition-shadow',
  modal: 'shadow-2xl',
  dropdown: 'shadow-lg',
};

// Usage
<div className="bg-white rounded-lg shadow-sm hover:shadow-md transition-shadow">
  Card
</div>
```

### 4.5 Borders & Radiuses

```tsx
const borders = {
  // Border widths
  border: 'border',           // 1px
  border2: 'border-2',        // 2px
  borderNone: 'border-0',
  
  // Border colors
  borderDefault: 'border-gray-200',
  borderHover: 'border-gray-300',
  borderFocus: 'border-primary-500',
  borderError: 'border-error-500',
};

const radiuses = {
  none: 'rounded-none',
  sm: 'rounded-sm',      // 2px
  md: 'rounded-md',      // 6px
  lg: 'rounded-lg',      // 8px
  xl: 'rounded-xl',      // 12px
  '2xl': 'rounded-2xl',  // 16px
  full: 'rounded-full',  // Circle
  
  // Component standards
  button: 'rounded-lg',
  input: 'rounded-lg',
  card: 'rounded-xl',
  modal: 'rounded-2xl',
  badge: 'rounded-full',
  avatar: 'rounded-full',
};
```

### 4.6 Breakpoints

```tsx
// Tailwind breakpoints
const breakpoints = {
  sm: '640px',   // Mobile landscape
  md: '768px',   // Tablet
  lg: '1024px',  // Desktop
  xl: '1280px',  // Large desktop
  '2xl': '1536px',
};

// Usage
<div className="
  grid grid-cols-1 
  md:grid-cols-2 
  lg:grid-cols-3 
  gap-4 md:gap-6
">
  Cards
</div>
```

### 4.7 Transitions & Animations

```tsx
const transitions = {
  default: 'transition-all duration-200 ease-in-out',
  fast: 'transition-all duration-150',
  slow: 'transition-all duration-300',
  
  // Specific properties
  colors: 'transition-colors duration-200',
  shadow: 'transition-shadow duration-200',
  transform: 'transition-transform duration-200',
};

// Animations
const animations = {
  fadeIn: 'animate-in fade-in duration-200',
  slideInFromRight: 'animate-in slide-in-from-right duration-300',
  spin: 'animate-spin', // Loading spinner
  pulse: 'animate-pulse', // Loading skeleton
};

// Usage
<button className="
  bg-primary-500 
  hover:bg-primary-600 
  transition-colors duration-200
  active:scale-95 transition-transform
">
  Click me
</button>
```

### 4.8 Z-Index Layers

```tsx
const zIndex = {
  base: 'z-0',
  dropdown: 'z-10',
  sticky: 'z-20',
  fixed: 'z-30',
  modalBackdrop: 'z-40',
  modal: 'z-50',
  popover: 'z-60',
  tooltip: 'z-70',
};
```

---

## 5. State Management

### 5.1 Global State (Zustand)

```tsx
// stores/userStore.ts
interface UserState {
  user: User | null;
  workspace: Workspace | null;
  plan: Plan;
  language: string;
  setUser: (user: User) => void;
  setWorkspace: (workspace: Workspace) => void;
  setLanguage: (lang: string) => void;
  logout: () => void;
}

const useUserStore = create<UserState>((set) => ({
  user: null,
  workspace: null,
  plan: 'free',
  language: 'en',
  setUser: (user) => set({ user }),
  setWorkspace: (workspace) => set({ workspace }),
  setLanguage: (lang) => set({ language: lang }),
  logout: () => set({ user: null, workspace: null }),
}));

// Usage in components
const { user, language, setLanguage } = useUserStore();
```

```tsx
// stores/uiStore.ts
interface UIState {
  sidebarCollapsed: boolean;
  theme: 'light' | 'dark';
  toggleSidebar: () => void;
  setTheme: (theme: 'light' | 'dark') => void;
}

const useUIStore = create<UIState>((set) => ({
  sidebarCollapsed: false,
  theme: 'light',
  toggleSidebar: () => set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),
  setTheme: (theme) => set({ theme }),
}));
```

```tsx
// stores/chatStore.ts
interface ChatState {
  activeChatId: string | null;
  messages: Record<string, Message[]>;
  streamingMessageId: string | null;
  addMessage: (chatId: string, message: Message) => void;
  updateStreamingMessage: (chatId: string, messageId: string, content: string) => void;
  setActiveChat: (chatId: string) => void;
}

const useChatStore = create<ChatState>((set) => ({
  activeChatId: null,
  messages: {},
  streamingMessageId: null,
  addMessage: (chatId, message) =>
    set((state) => ({
      messages: {
        ...state.messages,
        [chatId]: [...(state.messages[chatId] || []), message],
      },
    })),
  updateStreamingMessage: (chatId, messageId, content) =>
    set((state) => ({
      messages: {
        ...state.messages,
        [chatId]: state.messages[chatId].map((msg) =>
          msg.id === messageId ? { ...msg, content } : msg
        ),
      },
    })),
  setActiveChat: (chatId) => set({ activeChatId: chatId }),
}));
```

**What goes in global state:**
- User authentication data
- Current workspace
- UI preferences (sidebar, theme, language)
- Active chat session
- Real-time chat messages (for active session)
- Notifications

**What stays local:**
- Form inputs
- Modal open/close states
- Component-specific UI state
- Temporary selections

### 5.2 Server State (React Query)

```tsx
// hooks/useAgents.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';

// Fetch agents
export const useAgents = () => {
  return useQuery({
    queryKey: ['agents'],
    queryFn: async () => {
      const res = await fetch('/api/agents');
      return res.json();
    },
  });
};

// Fetch single agent
export const useAgent = (agentId: string) => {
  return useQuery({
    queryKey: ['agents', agentId],
    queryFn: async () => {
      const res = await fetch(`/api/agents/${agentId}`);
      return res.json();
    },
    enabled: !!agentId,
  });
};

// Create agent
export const useCreateAgent = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: async (agent: AgentConfig) => {
      const res = await fetch('/api/agents', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(agent),
      });
      return res.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agents'] });
    },
  });
};

// Update agent
export const useUpdateAgent = (agentId: string) => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: async (updates: Partial<AgentConfig>) => {
      const res = await fetch(`/api/agents/${agentId}`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(updates),
      });
      return res.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agents', agentId] });
      queryClient.invalidateQueries({ queryKey: ['agents'] });
    },
  });
};

// Delete agent
export const useDeleteAgent = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: async (agentId: string) => {
      await fetch(`/api/agents/${agentId}`, { method: 'DELETE' });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['agents'] });
    },
  });
};
```

```tsx
// hooks/useFiles.ts
export const useFiles = (folderId?: string) => {
  return useQuery({
    queryKey: ['files', folderId],
    queryFn: async () => {
      const url = folderId
        ? `/api/folders/${folderId}/files`
        : '/api/files';
      const res = await fetch(url);
      return res.json();
    },
  });
};

export const useUploadFile = (folderId: string) => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: async (files: File[]) => {
      const formData = new FormData();
      files.forEach((file) => formData.append('files', file));
      
      const res = await fetch(`/api/folders/${folderId}/files`, {
        method: 'POST',
        body: formData,
      });
      return res.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['files', folderId] });
    },
  });
};
```

```tsx
// hooks/useIntegrations.ts
export const useIntegrations = () => {
  return useQuery({
    queryKey: ['integrations'],
    queryFn: async () => {
      const res = await fetch('/api/integrations');
      return res.json();
    },
  });
};

export const useAddIntegration = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: async (integration: IntegrationConfig) => {
      const res = await fetch('/api/integrations', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(integration),
      });
      return res.json();
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['integrations'] });
    },
  });
};
```

**React Query strategies:**
- **Aggressive caching** for static data (agent templates, tool definitions)
- **Stale-while-revalidate** for dynamic data (agents, files, integrations)
- **Optimistic updates** for mutations (instant UI feedback)
- **Infinite queries** for chat history pagination
- **Query invalidation** on mutations

### 5.3 Form State (React Hook Form)

```tsx
// Example: Agent creation form
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';

const agentSchema = z.object({
  name: z.string().min(1, 'Name is required').max(50),
  avatar: z.string(),
  systemPrompt: z.string().min(10, 'System prompt must be at least 10 characters'),
  language: z.enum(['en', 'hi']),
  folderIds: z.array(z.string()),
  toolIds: z.array(z.string()),
  integrationIds: z.array(z.string()),
});

type AgentFormData = z.infer<typeof agentSchema>;

export function AgentBuilder({ agent, onSave }: AgentBuilderProps) {
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
    setValue,
    watch,
  } = useForm<AgentFormData>({
    resolver: zodResolver(agentSchema),
    defaultValues: agent || {
      name: '',
      avatar: '🤖',
      systemPrompt: '',
      language: 'en',
      folderIds: [],
      toolIds: [],
      integrationIds: [],
    },
  });
  
  const onSubmit = async (data: AgentFormData) => {
    await onSave(data);
  };
  
  return (
    <form onSubmit={handleSubmit(onSubmit)}>
      <Input
        label="Agent Name"
        {...register('name')}
        error={errors.name?.message}
      />
      
      <AvatarPicker
        value={watch('avatar')}
        onChange={(value) => setValue('avatar', value)}
      />
      
      <TextArea
        label="System Prompt"
        {...register('systemPrompt')}
        error={errors.systemPrompt?.message}
      />
      
      {/* ... other fields */}
      
      <Button type="submit" loading={isSubmitting}>
        Save Agent
      </Button>
    </form>
  );
}
```

### 5.4 Real-time State (WebSocket)

```tsx
// hooks/useChatStream.ts
import { useEffect, useState } from 'react';

export const useChatStream = (sessionId: string) => {
  const [isStreaming, setIsStreaming] = useState(false);
  const { addMessage, updateStreamingMessage } = useChatStore();
  
  const sendMessage = async (content: string, files?: File[]) => {
    // Add user message immediately
    const userMessage = {
      id: generateId(),
      role: 'user',
      content,
      timestamp: new Date(),
    };
    addMessage(sessionId, userMessage);
    
    // Create placeholder for assistant message
    const assistantMessageId = generateId();
    const assistantMessage = {
      id: assistantMessageId,
      role: 'assistant',
      content: '',
      timestamp: new Date(),
      streaming: true,
    };
    addMessage(sessionId, assistantMessage);
    setIsStreaming(true);
    
    // Stream response
    const formData = new FormData();
    formData.append('message', content);
    if (files) {
      files.forEach((file) => formData.append('files', file));
    }
    
    const response = await fetch(`/api/chat/sessions/${sessionId}/messages`, {
      method: 'POST',
      body: formData,
    });
    
    const reader = response.body?.getReader();
    const decoder = new TextDecoder();
    let accumulatedContent = '';
    
    if (reader) {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        
        const chunk = decoder.decode(value, { stream: true });
        accumulatedContent += chunk;
        
        // Update streaming message
        updateStreamingMessage(sessionId, assistantMessageId, accumulatedContent);
      }
    }
    
    setIsStreaming(false);
  };
  
  return {
    sendMessage,
    isStreaming,
  };
};
```

---

## 6. API Integration

### 6.1 API Client Setup

```tsx
// lib/apiClient.ts
import axios from 'axios';
import { useAuth } from '@clerk/nextjs';

const apiClient = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || '/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
apiClient.interceptors.request.use(async (config) => {
  const { getToken } = useAuth();
  const token = await getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Redirect to login
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default apiClient;
```

### 6.2 Type Definitions

```tsx
// types/index.ts
export interface User {
  id: string;
  clerkId: string;
  email: string;
  name: string;
  plan: 'free' | 'starter' | 'pro' | 'team';
  language: string;
  createdAt: Date;
}

export interface Workspace {
  id: string;
  userId: string;
  name: string;
  createdAt: Date;
}

export interface Folder {
  id: string;
  workspaceId: string;
  name: string;
  parentId?: string;
  fileCount: number;
  createdAt: Date;
}

export interface File {
  id: string;
  folderId: string;
  name: string;
  type: string;
  size: number;
  s3Key: string;
  thumbnailUrl?: string;
  vectorStatus: 'pending' | 'processing' | 'ready' | 'error';
  createdAt: Date;
}

export interface Agent {
  id: string;
  workspaceId: string;
  name: string;
  avatar: string;
  systemPrompt: string;
  language: string;
  isPublic: boolean;
  templateId?: string;
  folderIds: string[];
  toolIds: string[];
  integrationIds: string[];
  createdAt: Date;
}

export interface AgentTemplate {
  id: string;
  name: string;
  avatar: string;
  description: string;
  category: string;
  systemPrompt: string;
  toolIds: string[];
  isPro: boolean;
}

export interface Integration {
  id: string;
  userId: string;
  type: string;
  name: string;
  config: Record<string, any>;
  status: 'active' | 'error' | 'pending' | 'revoked';
  createdAt: Date;
  lastUsed?: Date;
}

export interface ChatSession {
  id: string;
  userId: string;
  agentId?: string;
  title: string;
  createdAt: Date;
  lastMessageAt: Date;
}

export interface Message {
  id: string;
  sessionId: string;
  role: 'user' | 'assistant' | 'tool';
  content: string;
  toolCalls?: ToolCall[];
  sources?: Source[];
  timestamp: Date;
  streaming?: boolean;
}

export interface ToolCall {
  id: string;
  name: string;
  status: 'running' | 'success' | 'error';
  result?: string;
  error?: string;
}

export interface Source {
  id: string;
  fileName: string;
  snippet: string;
  page?: number;
  score?: number;
}

export interface Tool {
  id: string;
  name: string;
  description: string;
  parameters: Record<string, any>;
  requiresPro: boolean;
  requiresIntegration?: string;
}

export interface Usage {
  messagesUsed: number;
  messagesLimit: number;
  filesUsed: number;
  filesLimit: number;
  storageUsed: number;
  storageLimit: number;
  resetDate: Date;
}
```

---

## 7. Routing Structure

```
app/
├── (public)/
│   ├── layout.tsx              # Public layout (no auth)
│   ├── page.tsx                # Landing page (/)
│   ├── pricing/
│   │   └── page.tsx
│   ├── about/
│   │   └── page.tsx
│   └── login/
│       └── page.tsx
│
├── (auth)/                     # Protected routes
│   ├── layout.tsx              # Auth layout (Clerk middleware)
│   ├── onboarding/
│   │   ├── welcome/
│   │   │   └── page.tsx
│   │   ├── workspace/
│   │   │   └── page.tsx
│   │   └── agents/
│   │       └── page.tsx
│   │
│   ├── dashboard/
│   │   └── page.tsx
│   │
│   ├── chat/
│   │   ├── page.tsx            # General chat
│   │   └── sessions/
│   │       └── [sessionId]/
│   │           └── page.tsx
│   │
│   ├── agents/
│   │   ├── page.tsx            # Agent list
│   │   ├── new/
│   │   │   └── page.tsx
│   │   ├── templates/
│   │   │   └── page.tsx
│   │   └── [agentId]/
│   │       ├── page.tsx        # Agent details
│   │       ├── edit/
│   │       │   └── page.tsx
│   │       └── chat/
│   │           └── page.tsx
│   │
│   ├── files/
│   │   ├── page.tsx            # File manager root
│   │   └── folders/
│   │       └── [folderId]/
│   │           └── page.tsx
│   │
│   ├── integrations/
│   │   ├── page.tsx
│   │   ├── new/
│   │   │   └── page.tsx
│   │   └── [integrationId]/
│   │       └── page.tsx
│   │
│   ├── settings/
│   │   ├── page.tsx
│   │   ├── billing/
│   │   │   └── page.tsx
│   │   └── api/
│   │       └── page.tsx
│   │
│   └── workspace/
│       └── page.tsx
│
├── api/                        # API routes (proxy to backend)
│   ├── auth/
│   │   └── webhook/
│   │       └── route.ts
│   ├── agents/
│   │   └── route.ts
│   ├── files/
│   │   └── route.ts
│   └── chat/
│       └── route.ts
│
└── error.tsx                   # Global error boundary
```

---

## 8. Accessibility & Internationalization

### 8.1 Accessibility

**Requirements:**
- All interactive elements keyboard accessible
- ARIA labels on icons and buttons
- Focus visible styles
- Color contrast ≥ 4.5:1 (WCAG AA)
- Screen reader friendly
- Skip to content link
- Form validation announces errors

```tsx
// Example accessible button
<button
  onClick={handleSave}
  disabled={isLoading}
  aria-label="Save agent configuration"
  aria-busy={isLoading}
  className="focus:ring-2 focus:ring-primary-500 focus:outline-none"
>
  {isLoading ? <LoadingSpinner aria-hidden /> : 'Save'}
</button>
```

### 8.2 Internationalization (i18n)

**Strategy:** next-intl for i18n

```tsx
// messages/en.json
{
  "dashboard": {
    "title": "Dashboard",
    "welcome": "Welcome back, {name}!",
    "createAgent": "Create Agent"
  },
  "agents": {
    "title": "My Agents",
    "noAgents": "No agents yet. Create your first agent to get started.",
    "createButton": "Create Agent"
  }
}

// messages/hi.json
{
  "dashboard": {
    "title": "डैशबोर्ड",
    "welcome": "वापसी पर स्वागत है, {name}!",
    "createAgent": "एजेंट बनाएं"
  },
  "agents": {
    "title": "मेरे एजेंट",
    "noAgents": "अभी तक कोई एजेंट नहीं। शुरू करने के लिए अपना पहला एजेंट बनाएं।",
    "createButton": "एजेंट बनाएं"
  }
}

// Usage
import { useTranslations } from 'next-intl';

function Dashboard() {
  const t = useTranslations('dashboard');
  const { user } = useUserStore();
  
  return (
    <div>
      <h1>{t('title')}</h1>
      <p>{t('welcome', { name: user.name })}</p>
      <Button>{t('createAgent')}</Button>
    </div>
  );
}
```

---

## 9. Performance Optimization

### 9.1 Code Splitting

```tsx
// Lazy load heavy components
import dynamic from 'next/dynamic';

const FilePreviewModal = dynamic(() => import('@/components/FilePreviewModal'), {
  loading: () => <LoadingSpinner />,
  ssr: false,
});

const PDFViewer = dynamic(() => import('@/components/PDFViewer'), {
  loading: () => <Skeleton height={400} />,
  ssr: false,
});
```

### 9.2 Image Optimization

```tsx
import Image from 'next/image';

<Image
  src={agent.avatar}
  alt={agent.name}
  width={48}
  height={48}
  className="rounded-full"
  priority={false}
  loading="lazy"
/>
```

### 9.3 Debouncing & Throttling

```tsx
// Search debounce
import { useDebouncedCallback } from 'use-debounce';

const handleSearch = useDebouncedCallback((query: string) => {
  setSearchQuery(query);
}, 300);

<Input
  placeholder="Search agents..."
  onChange={(e) => handleSearch(e.target.value)}
/>
```

### 9.4 Virtual Scrolling

```tsx
// For long lists (file grid, message history)
import { useVirtualizer } from '@tanstack/react-virtual';

function FileGrid({ files }: FileGridProps) {
  const parentRef = useRef<HTMLDivElement>(null);
  
  const virtualizer = useVirtualizer({
    count: files.length,
    getScrollElement: () => parentRef.current,
    estimateSize: () => 200, // Estimated item height
  });
  
  return (
    <div ref={parentRef} style={{ height: '600px', overflow: 'auto' }}>
      <div style={{ height: `${virtualizer.getTotalSize()}px`, position: 'relative' }}>
        {virtualizer.getVirtualItems().map((item) => (
          <div
            key={item.key}
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              width: '100%',
              transform: `translateY(${item.start}px)`,
            }}
          >
            <FileCard file={files[item.index]} />
          </div>
        ))}
      </div>
    </div>
  );
}
```

---

## 10. Testing Strategy

### 10.1 Unit Tests (Vitest)

```tsx
// components/Button.test.tsx
import { render, screen, fireEvent } from '@testing-library/react';
import { Button } from './Button';

describe('Button', () => {
  it('renders with text', () => {
    render(<Button>Click me</Button>);
    expect(screen.getByText('Click me')).toBeInTheDocument();
  });
  
  it('calls onClick when clicked', () => {
    const handleClick = vi.fn();
    render(<Button onClick={handleClick}>Click me</Button>);
    fireEvent.click(screen.getByText('Click me'));
    expect(handleClick).toHaveBeenCalledTimes(1);
  });
  
  it('shows loading state', () => {
    render(<Button loading>Save</Button>);
    expect(screen.getByRole('button')).toBeDisabled();
    expect(screen.getByLabelText('Loading')).toBeInTheDocument();
  });
});
```

### 10.2 Integration Tests (Playwright)

```tsx
// e2e/agent-creation.spec.ts
import { test, expect } from '@playwright/test';

test('create new agent', async ({ page }) => {
  await page.goto('/agents/new');
  
  await page.fill('[name="name"]', 'Test Agent');
  await page.click('[data-testid="avatar-picker"]');
  await page.click('[data-emoji="🤖"]');
  await page.fill('[name="systemPrompt"]', 'You are a helpful assistant.');
  
  await page.click('button[type="submit"]');
  
  await expect(page).toHaveURL(/\/agents\/[a-z0-9-]+/);
  await expect(page.locator('h1')).toContainText('Test Agent');
});
```

---

## 11. Environment Variables

```bash
# .env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY=pk_test_...
CLERK_SECRET_KEY=sk_test_...
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_test_...
```

---

## 12. Deployment Checklist

- [ ] Environment variables configured
- [ ] Build passes (`npm run build`)
- [ ] Type checking passes (`npm run type-check`)
- [ ] Linting passes (`npm run lint`)
- [ ] Tests pass (`npm run test`)
- [ ] Lighthouse score > 90
- [ ] Mobile responsiveness verified
- [ ] i18n strings complete (EN + HI)
- [ ] Error boundaries in place
- [ ] Analytics configured
- [ ] SEO meta tags
- [ ] Favicon and OG images

---

**End of Frontend Specification**

This document should give any frontend developer everything they need to build AgentForge's frontend from scratch. All components, pages, routes, state management, and design tokens are defined.
