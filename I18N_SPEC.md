# AgentForge - Internationalization (i18n) Specification

**Version:** 1.0  
**Date:** February 12, 2026  
**Stack:** next-intl (Next.js App Router)

---

## 1. Supported Languages

### 1.1 Launch Languages (Phase 1)

| Code | Language | Status | Priority | Notes |
|------|----------|--------|----------|-------|
| `en` | English | ✅ Ready | Default | Primary language |
| `hi` | हिंदी (Hindi) | ✅ Ready | High | Primary secondary language for Indian market |

### 1.2 Planned Languages (Phase 2+)

| Code | Language | Target Phase | Market |
|------|----------|--------------|--------|
| `ta` | தமிழ் (Tamil) | Phase 2 | South India |
| `te` | తెలుగు (Telugu) | Phase 2 | South India |
| `bn` | বাংলা (Bengali) | Phase 2 | East India |
| `mr` | मराठी (Marathi) | Phase 3 | West India |
| `gu` | ગુજરાતી (Gujarati) | Phase 3 | West India |
| `kn` | ಕನ್ನಡ (Kannada) | Phase 3 | South India |
| `pa` | ਪੰਜਾਬੀ (Punjabi) | Phase 3 | North India |

**Default language:** English (`en`)  
**Fallback behavior:** If translation missing in selected language → fall back to English

---

## 2. Translation File Structure

### 2.1 Directory Layout

```
messages/
├── en/
│   ├── common.json              # Shared UI elements
│   ├── navigation.json          # Nav items, breadcrumbs
│   ├── auth.json                # Login, signup, onboarding
│   ├── dashboard.json           # Dashboard page
│   ├── agents.json              # Agent pages & components
│   ├── chat.json                # Chat interface
│   ├── files.json               # File manager
│   ├── integrations.json        # Integrations
│   ├── settings.json            # Settings pages
│   ├── pricing.json             # Pricing page
│   ├── landing.json             # Landing page
│   ├── errors.json              # Error messages
│   └── tools.json               # Tool names & descriptions
│
├── hi/
│   ├── common.json
│   ├── navigation.json
│   ├── auth.json
│   ├── dashboard.json
│   ├── agents.json
│   ├── chat.json
│   ├── files.json
│   ├── integrations.json
│   ├── settings.json
│   ├── pricing.json
│   ├── landing.json
│   ├── errors.json
│   └── tools.json
│
└── [future languages...]
```

### 2.2 Namespace Organization

| Namespace | Purpose | Example Keys |
|-----------|---------|--------------|
| `common` | Buttons, labels, general UI | `save`, `cancel`, `delete`, `loading` |
| `navigation` | Navigation menu, breadcrumbs | `dashboard`, `agents`, `files` |
| `auth` | Authentication flow | `login`, `signup`, `welcome` |
| `dashboard` | Dashboard page | `title`, `recentChats`, `quickActions` |
| `agents` | Agent management | `createAgent`, `editAgent`, `systemPrompt` |
| `chat` | Chat interface | `sendMessage`, `typing`, `sources` |
| `files` | File management | `uploadFile`, `deleteFile`, `folderName` |
| `integrations` | Integrations | `connectService`, `testConnection` |
| `settings` | Settings pages | `profile`, `preferences`, `billing` |
| `pricing` | Pricing page | `plans`, `features`, `upgrade` |
| `landing` | Landing page | `hero`, `features`, `testimonials` |
| `errors` | Error messages | `notFound`, `serverError`, `validation` |
| `tools` | Tool descriptions | `pdfExtract`, `webSearch`, `translate` |

---

## 3. Complete Translation Keys

### 3.1 Common (`common.json`)

```json
{
  "buttons": {
    "save": "Save",
    "cancel": "Cancel",
    "delete": "Delete",
    "edit": "Edit",
    "create": "Create",
    "add": "Add",
    "remove": "Remove",
    "close": "Close",
    "back": "Back",
    "next": "Next",
    "previous": "Previous",
    "done": "Done",
    "submit": "Submit",
    "confirm": "Confirm",
    "continue": "Continue",
    "skip": "Skip",
    "upload": "Upload",
    "download": "Download",
    "copy": "Copy",
    "share": "Share",
    "search": "Search",
    "filter": "Filter",
    "sort": "Sort",
    "refresh": "Refresh",
    "retry": "Retry",
    "viewAll": "View All",
    "learnMore": "Learn More",
    "getStarted": "Get Started",
    "upgrade": "Upgrade",
    "loading": "Loading...",
    "saving": "Saving...",
    "deleting": "Deleting...",
    "processing": "Processing..."
  },
  
  "labels": {
    "name": "Name",
    "description": "Description",
    "email": "Email",
    "password": "Password",
    "language": "Language",
    "date": "Date",
    "time": "Time",
    "status": "Status",
    "type": "Type",
    "size": "Size",
    "created": "Created",
    "updated": "Updated",
    "lastUsed": "Last Used",
    "active": "Active",
    "inactive": "Inactive",
    "enabled": "Enabled",
    "disabled": "Disabled",
    "all": "All",
    "none": "None",
    "other": "Other"
  },
  
  "status": {
    "success": "Success",
    "error": "Error",
    "warning": "Warning",
    "info": "Info",
    "pending": "Pending",
    "processing": "Processing",
    "completed": "Completed",
    "failed": "Failed",
    "ready": "Ready"
  },
  
  "messages": {
    "saved": "Saved successfully",
    "deleted": "Deleted successfully",
    "copied": "Copied to clipboard",
    "uploadSuccess": "File uploaded successfully",
    "uploadError": "Failed to upload file",
    "noResults": "No results found",
    "loading": "Loading...",
    "tryAgain": "Something went wrong. Please try again.",
    "confirm": "Are you sure?",
    "cannotUndo": "This action cannot be undone.",
    "required": "This field is required"
  },
  
  "time": {
    "justNow": "Just now",
    "minuteAgo": "{count} minute ago",
    "minutesAgo": "{count} minutes ago",
    "hourAgo": "{count} hour ago",
    "hoursAgo": "{count} hours ago",
    "dayAgo": "{count} day ago",
    "daysAgo": "{count} days ago",
    "weekAgo": "{count} week ago",
    "weeksAgo": "{count} weeks ago",
    "monthAgo": "{count} month ago",
    "monthsAgo": "{count} months ago",
    "yearAgo": "{count} year ago",
    "yearsAgo": "{count} years ago"
  },
  
  "validation": {
    "required": "This field is required",
    "email": "Please enter a valid email",
    "minLength": "Must be at least {min} characters",
    "maxLength": "Must be no more than {max} characters",
    "url": "Please enter a valid URL",
    "number": "Please enter a valid number",
    "positive": "Must be a positive number"
  }
}
```

### 3.2 Navigation (`navigation.json`)

```json
{
  "main": {
    "dashboard": "Dashboard",
    "chat": "Chat",
    "agents": "My Agents",
    "files": "Files",
    "integrations": "Integrations",
    "settings": "Settings",
    "billing": "Billing",
    "help": "Help",
    "docs": "Documentation"
  },
  
  "sections": {
    "main": "Main",
    "workspace": "Workspace",
    "account": "Account"
  },
  
  "mobile": {
    "home": "Home",
    "chat": "Chat",
    "agents": "Agents",
    "more": "More",
    "menu": "Menu"
  },
  
  "user": {
    "profile": "Profile",
    "settings": "Settings",
    "logout": "Logout",
    "switchWorkspace": "Switch Workspace"
  },
  
  "breadcrumbs": {
    "home": "Home",
    "agents": "Agents",
    "files": "Files",
    "integrations": "Integrations",
    "settings": "Settings",
    "new": "New",
    "edit": "Edit",
    "chat": "Chat"
  }
}
```

### 3.3 Authentication & Onboarding (`auth.json`)

```json
{
  "login": {
    "title": "Welcome Back",
    "subtitle": "Sign in to your account",
    "email": "Email address",
    "password": "Password",
    "forgotPassword": "Forgot password?",
    "submit": "Sign In",
    "noAccount": "Don't have an account?",
    "signUp": "Sign up",
    "withGoogle": "Continue with Google",
    "withGithub": "Continue with GitHub"
  },
  
  "signup": {
    "title": "Get Started",
    "subtitle": "Create your free account",
    "name": "Full name",
    "email": "Email address",
    "password": "Password",
    "confirmPassword": "Confirm password",
    "submit": "Create Account",
    "hasAccount": "Already have an account?",
    "signIn": "Sign in",
    "terms": "By signing up, you agree to our {terms} and {privacy}",
    "termsLink": "Terms of Service",
    "privacyLink": "Privacy Policy"
  },
  
  "onboarding": {
    "welcome": {
      "title": "Welcome to AgentForge!",
      "subtitle": "Let's set up your account",
      "nameLabel": "What should we call you?",
      "namePlaceholder": "Enter your name",
      "languageLabel": "Preferred language",
      "languageHelp": "You can change this later in settings"
    },
    
    "workspace": {
      "title": "Create Your Workspace",
      "subtitle": "A workspace organizes your agents and files",
      "nameLabel": "Workspace name",
      "namePlaceholder": "My Workspace",
      "nameHelp": "e.g., 'Personal', 'Acme Inc', 'Marketing Team'"
    },
    
    "agents": {
      "title": "Choose Your First Agent",
      "subtitle": "Pick a pre-built agent to get started quickly",
      "skip": "Skip for now",
      "categories": {
        "all": "All",
        "documents": "Documents",
        "data": "Data",
        "research": "Research",
        "productivity": "Productivity"
      }
    },
    
    "progress": {
      "step": "Step {current} of {total}",
      "welcome": "Welcome",
      "workspace": "Workspace",
      "agents": "First Agent",
      "complete": "Complete"
    }
  }
}
```

### 3.4 Dashboard (`dashboard.json`)

```json
{
  "title": "Dashboard",
  "welcome": "Welcome back, {name}!",
  "welcomeNew": "Welcome to AgentForge, {name}!",
  
  "quickActions": {
    "title": "Quick Actions",
    "newChat": "New Chat",
    "createAgent": "Create Agent",
    "uploadFiles": "Upload Files",
    "addIntegration": "Add Integration"
  },
  
  "stats": {
    "title": "Usage Today",
    "messages": "Messages",
    "agents": "Agents",
    "files": "Files",
    "integrations": "Integrations",
    "limit": "of {limit}"
  },
  
  "recentChats": {
    "title": "Recent Chats",
    "empty": "No recent chats. Start a conversation!",
    "viewAll": "View All Chats",
    "generalChat": "General Chat",
    "withAgent": "with {agentName}",
    "messagesCount": "{count} messages",
    "lastMessage": "Last message {time}"
  },
  
  "recentAgents": {
    "title": "Your Agents",
    "empty": "No agents yet. Create your first agent!",
    "viewAll": "View All Agents",
    "lastUsed": "Used {time}",
    "neverUsed": "Never used"
  },
  
  "usage": {
    "title": "Usage This Month",
    "messages": "{used} / {limit} messages",
    "storage": "{used} / {limit} storage",
    "nearLimit": "You're close to your limit",
    "exceeded": "You've exceeded your limit",
    "upgradePrompt": "Upgrade for unlimited messages",
    "resetsOn": "Resets on {date}"
  }
}
```

### 3.5 Agents (`agents.json`)

```json
{
  "list": {
    "title": "My Agents",
    "createButton": "Create Agent",
    "empty": {
      "title": "No agents yet",
      "description": "Create your first agent to get started",
      "action": "Create Agent"
    },
    "search": "Search agents...",
    "tabs": {
      "myAgents": "My Agents",
      "templates": "Templates",
      "public": "Public Agents"
    },
    "filters": {
      "all": "All",
      "recent": "Recently Used",
      "favorites": "Favorites"
    }
  },
  
  "templates": {
    "title": "Pre-built Agent Templates",
    "subtitle": "Start with a ready-made agent",
    "categories": {
      "all": "All",
      "documents": "Documents",
      "data": "Data Analysis",
      "research": "Research",
      "productivity": "Productivity",
      "language": "Language"
    },
    "activate": "Activate",
    "activated": "Activated",
    "proBadge": "Pro",
    "proRequired": "Requires Pro plan"
  },
  
  "card": {
    "edit": "Edit",
    "delete": "Delete",
    "chat": "Chat",
    "view": "View Details",
    "clone": "Clone",
    "share": "Share",
    "lastUsed": "Last used {time}",
    "neverUsed": "Never used",
    "messageCount": "{count} messages",
    "isPublic": "Public",
    "isTemplate": "Template"
  },
  
  "builder": {
    "titleNew": "Create New Agent",
    "titleEdit": "Edit Agent",
    "sections": {
      "basic": "Basic Information",
      "prompt": "Instructions",
      "knowledge": "Knowledge Base",
      "tools": "Tools",
      "integrations": "Integrations",
      "advanced": "Advanced Settings"
    },
    
    "basic": {
      "name": "Agent Name",
      "namePlaceholder": "My Finance Assistant",
      "nameHelp": "Give your agent a descriptive name",
      "avatar": "Avatar",
      "avatarHelp": "Choose an emoji or upload an image",
      "description": "Description",
      "descriptionPlaceholder": "Describe what this agent does",
      "language": "Response Language",
      "languageHelp": "Primary language for agent responses"
    },
    
    "prompt": {
      "label": "System Prompt",
      "placeholder": "You are a helpful assistant that...",
      "help": "Define your agent's personality and instructions",
      "examples": "View Examples",
      "tips": {
        "title": "Tips for writing prompts",
        "tip1": "Be specific about the agent's role and expertise",
        "tip2": "Define the tone (formal, friendly, professional)",
        "tip3": "Specify output format if needed (bullet points, paragraphs)",
        "tip4": "Mention any constraints or limitations"
      }
    },
    
    "knowledge": {
      "label": "Folders",
      "help": "Select folders this agent can search",
      "noFolders": "No folders yet. Upload files to create folders.",
      "selected": "{count} folders selected",
      "selectAll": "Select All",
      "clearAll": "Clear All"
    },
    
    "tools": {
      "label": "Tools",
      "help": "Enable tools this agent can use",
      "noTools": "No tools available",
      "selected": "{count} tools enabled",
      "requiresIntegration": "Requires {integration}",
      "requiresPro": "Pro plan required"
    },
    
    "integrations": {
      "label": "Integrations",
      "help": "Connect services this agent can access",
      "noIntegrations": "No integrations connected",
      "selected": "{count} integrations",
      "addIntegration": "Add Integration"
    },
    
    "actions": {
      "save": "Save Agent",
      "cancel": "Cancel",
      "saving": "Saving...",
      "delete": "Delete Agent",
      "confirmDelete": "Are you sure you want to delete this agent?"
    }
  },
  
  "details": {
    "tabs": {
      "overview": "Overview",
      "edit": "Edit",
      "chat": "Chat",
      "analytics": "Analytics"
    },
    
    "overview": {
      "about": "About",
      "knowledge": "Knowledge Base",
      "tools": "Available Tools",
      "integrations": "Connected Services",
      "stats": "Statistics",
      "created": "Created {date}",
      "lastUsed": "Last used {date}",
      "totalMessages": "{count} messages",
      "totalChats": "{count} chats"
    },
    
    "analytics": {
      "title": "Agent Analytics",
      "messages": "Total Messages",
      "chats": "Chat Sessions",
      "avgResponse": "Avg Response Time",
      "topTools": "Most Used Tools",
      "noData": "Not enough data yet"
    }
  }
}
```

### 3.6 Chat (`chat.json`)

```json
{
  "title": "Chat",
  "generalChat": "General Chat",
  "newChat": "New Chat",
  
  "input": {
    "placeholder": "Type a message...",
    "placeholderWithAgent": "Ask {agentName}...",
    "send": "Send",
    "upload": "Upload file",
    "voice": "Voice input",
    "maxLength": "{current} / {max} characters"
  },
  
  "messages": {
    "you": "You",
    "agent": "Agent",
    "system": "System",
    "typing": "{agentName} is typing...",
    "thinking": "Thinking...",
    "regenerate": "Regenerate",
    "copy": "Copy",
    "copied": "Copied!",
    "delete": "Delete",
    "edit": "Edit"
  },
  
  "sources": {
    "title": "Sources",
    "from": "From {fileName}",
    "page": "Page {page}",
    "relevance": "Relevance: {score}%",
    "viewFile": "View File"
  },
  
  "tools": {
    "executing": "Executing {tool}...",
    "success": "✓ {tool} completed",
    "error": "✗ {tool} failed: {error}",
    "results": "Results"
  },
  
  "sessions": {
    "title": "Chat History",
    "empty": "No chat history yet",
    "search": "Search chats...",
    "today": "Today",
    "yesterday": "Yesterday",
    "lastWeek": "Last 7 Days",
    "lastMonth": "Last 30 Days",
    "older": "Older",
    "delete": "Delete Chat",
    "rename": "Rename",
    "export": "Export"
  },
  
  "empty": {
    "title": "Start a Conversation",
    "subtitle": "Ask me anything or choose a suggestion",
    "suggestions": {
      "analyze": "Analyze this document",
      "summarize": "Summarize key points",
      "translate": "Translate to Hindi",
      "explain": "Explain this concept"
    }
  },
  
  "errors": {
    "sendFailed": "Failed to send message",
    "loadFailed": "Failed to load chat",
    "quotaExceeded": "Daily message limit reached",
    "retry": "Retry",
    "upgrade": "Upgrade Plan"
  }
}
```

### 3.7 Files (`files.json`)

```json
{
  "title": "Files",
  "uploadButton": "Upload Files",
  
  "folders": {
    "title": "Folders",
    "new": "New Folder",
    "rename": "Rename",
    "delete": "Delete",
    "move": "Move",
    "empty": "No folders yet",
    "root": "All Files",
    "createDialog": {
      "title": "Create Folder",
      "name": "Folder name",
      "placeholder": "Documents",
      "create": "Create",
      "cancel": "Cancel"
    },
    "deleteDialog": {
      "title": "Delete Folder?",
      "message": "This will delete all files in this folder. This action cannot be undone.",
      "confirm": "Delete",
      "cancel": "Cancel"
    }
  },
  
  "upload": {
    "title": "Upload Files",
    "dragDrop": "Drag and drop files here",
    "or": "or",
    "browse": "Browse files",
    "maxSize": "Max file size: {size}",
    "maxFiles": "Max {count} files",
    "accepted": "Accepted: {types}",
    "uploading": "Uploading {current} of {total}...",
    "success": "{count} files uploaded",
    "error": "Upload failed: {error}",
    "cancel": "Cancel Upload"
  },
  
  "file": {
    "download": "Download",
    "delete": "Delete",
    "rename": "Rename",
    "move": "Move to folder",
    "preview": "Preview",
    "share": "Share",
    "details": "Details"
  },
  
  "list": {
    "empty": {
      "title": "No files yet",
      "description": "Upload files to use in your agents",
      "action": "Upload Files"
    },
    "search": "Search files...",
    "view": {
      "grid": "Grid view",
      "list": "List view"
    },
    "sort": {
      "name": "Name",
      "date": "Date",
      "size": "Size",
      "type": "Type"
    },
    "selected": "{count} selected",
    "selectAll": "Select All",
    "clearSelection": "Clear"
  },
  
  "status": {
    "pending": "Pending",
    "processing": "Processing...",
    "ready": "Ready",
    "error": "Error",
    "vectorizing": "Vectorizing for search..."
  },
  
  "details": {
    "name": "Name",
    "type": "Type",
    "size": "Size",
    "created": "Created",
    "modified": "Modified",
    "folder": "Folder",
    "usedBy": "Used by {count} agents",
    "status": "Status"
  }
}
```

### 3.8 Integrations (`integrations.json`)

```json
{
  "title": "Integrations",
  "addButton": "Add Integration",
  
  "list": {
    "empty": {
      "title": "No integrations yet",
      "description": "Connect services to extend your agents' capabilities",
      "action": "Add Integration"
    },
    "connected": "Connected",
    "error": "Error",
    "pending": "Pending",
    "lastUsed": "Last used {time}",
    "neverUsed": "Never used",
    "usedBy": "Used by {count} agents"
  },
  
  "types": {
    "googleCalendar": "Google Calendar",
    "googleDrive": "Google Drive",
    "notion": "Notion",
    "googleSheets": "Google Sheets",
    "postgresql": "PostgreSQL",
    "mysql": "MySQL",
    "customApi": "Custom API",
    "ssh": "SSH Server",
    "slack": "Slack",
    "whatsapp": "WhatsApp"
  },
  
  "wizard": {
    "title": "Add Integration",
    "selectType": "Select Integration Type",
    "configure": "Configure",
    "test": "Test Connection",
    "complete": "Complete",
    
    "oauth": {
      "connect": "Connect with {provider}",
      "connecting": "Connecting...",
      "success": "Connected successfully!",
      "error": "Connection failed: {error}",
      "permissions": "This will grant access to:",
      "cancel": "Cancel"
    },
    
    "manual": {
      "title": "Configuration",
      "name": "Integration Name",
      "namePlaceholder": "My Database",
      "host": "Host",
      "port": "Port",
      "database": "Database",
      "username": "Username",
      "password": "Password",
      "connectionString": "Connection String",
      "apiUrl": "API URL",
      "apiKey": "API Key",
      "save": "Save Configuration"
    },
    
    "test": {
      "title": "Test Connection",
      "testing": "Testing...",
      "success": "Connection successful!",
      "error": "Connection failed",
      "errorDetails": "Error: {message}",
      "retry": "Retry",
      "skip": "Skip Test"
    }
  },
  
  "details": {
    "title": "Integration Details",
    "status": "Status",
    "connectedOn": "Connected on {date}",
    "lastUsed": "Last used {date}",
    "usedBy": "Used by Agents",
    "test": "Test Connection",
    "reconnect": "Reconnect",
    "revoke": "Revoke Access",
    "delete": "Delete Integration",
    "logs": "Activity Logs",
    "noLogs": "No activity yet"
  },
  
  "actions": {
    "test": "Test Connection",
    "reconnect": "Reconnect",
    "revoke": "Revoke",
    "delete": "Delete",
    "confirmRevoke": "Are you sure you want to revoke access?",
    "confirmDelete": "Are you sure you want to delete this integration?"
  }
}
```

### 3.9 Settings (`settings.json`)

```json
{
  "title": "Settings",
  
  "tabs": {
    "profile": "Profile",
    "preferences": "Preferences",
    "billing": "Billing",
    "security": "Security",
    "api": "API Access"
  },
  
  "profile": {
    "title": "Profile",
    "name": "Full Name",
    "email": "Email Address",
    "avatar": "Profile Picture",
    "uploadAvatar": "Upload Photo",
    "removeAvatar": "Remove Photo",
    "save": "Save Changes",
    "saved": "Profile updated"
  },
  
  "preferences": {
    "title": "Preferences",
    "language": {
      "label": "Language",
      "help": "Interface language"
    },
    "theme": {
      "label": "Theme",
      "light": "Light",
      "dark": "Dark",
      "system": "System"
    },
    "notifications": {
      "title": "Notifications",
      "email": "Email notifications",
      "usage": "Usage alerts",
      "news": "Product updates",
      "marketing": "Marketing emails"
    }
  },
  
  "billing": {
    "title": "Billing & Subscription",
    "currentPlan": "Current Plan",
    "planName": "{plan} Plan",
    "planPrice": "₹{price}/month",
    "planStatus": "Active until {date}",
    "usage": {
      "title": "Usage This Month",
      "messages": "Messages: {used} / {limit}",
      "storage": "Storage: {used} / {limit}",
      "agents": "Agents: {used} / {limit}"
    },
    "upgrade": "Upgrade Plan",
    "downgrade": "Downgrade",
    "cancel": "Cancel Subscription",
    "reactivate": "Reactivate",
    "invoices": {
      "title": "Invoices",
      "date": "Date",
      "amount": "Amount",
      "status": "Status",
      "download": "Download",
      "empty": "No invoices yet"
    },
    "payment": {
      "title": "Payment Method",
      "card": "Card ending in {last4}",
      "expires": "Expires {date}",
      "update": "Update Payment Method",
      "add": "Add Payment Method"
    }
  },
  
  "security": {
    "title": "Security",
    "password": {
      "title": "Password",
      "current": "Current Password",
      "new": "New Password",
      "confirm": "Confirm Password",
      "change": "Change Password",
      "changed": "Password changed successfully"
    },
    "sessions": {
      "title": "Active Sessions",
      "current": "Current Session",
      "lastActive": "Last active {time}",
      "revoke": "Revoke",
      "revokeAll": "Revoke All Other Sessions"
    },
    "deleteAccount": {
      "title": "Delete Account",
      "description": "Permanently delete your account and all data",
      "button": "Delete Account",
      "confirm": "Are you sure? This cannot be undone.",
      "typeToConfirm": "Type DELETE to confirm"
    }
  },
  
  "api": {
    "title": "API Access",
    "proOnly": "Available on Pro plan and above",
    "description": "Use the AgentForge API to integrate agents into your applications",
    "keys": {
      "title": "API Keys",
      "generate": "Generate New Key",
      "name": "Key Name",
      "namePlaceholder": "Production API",
      "created": "Created {date}",
      "lastUsed": "Last used {date}",
      "neverUsed": "Never used",
      "revoke": "Revoke",
      "copy": "Copy Key",
      "copied": "Copied!",
      "hidden": "••••••••••••••••",
      "empty": "No API keys yet"
    },
    "docs": {
      "title": "Documentation",
      "viewDocs": "View API Documentation",
      "examples": "Code Examples"
    }
  }
}
```

### 3.10 Pricing (`pricing.json`)

```json
{
  "title": "Pricing",
  "subtitle": "Choose the plan that's right for you",
  "monthly": "Monthly",
  "yearly": "Yearly",
  "save": "Save {percent}%",
  
  "plans": {
    "free": {
      "name": "Free",
      "price": "₹0",
      "description": "Perfect for trying out AgentForge",
      "cta": "Get Started",
      "current": "Current Plan"
    },
    "starter": {
      "name": "Starter",
      "price": "₹499",
      "description": "For individuals getting serious",
      "cta": "Upgrade to Starter",
      "popular": "Most Popular"
    },
    "pro": {
      "name": "Pro",
      "price": "₹1,499",
      "description": "For power users and professionals",
      "cta": "Upgrade to Pro"
    },
    "team": {
      "name": "Team",
      "price": "₹3,999",
      "description": "For teams and organizations",
      "cta": "Upgrade to Team"
    }
  },
  
  "features": {
    "messages": "{count} messages per day",
    "messagesUnlimited": "Unlimited messages",
    "agents": "{count} agents",
    "storage": "{size} storage",
    "prebuilt": "{count} pre-built agents",
    "prebuiltAll": "All pre-built agents",
    "customAgents": "Custom agents",
    "integrations": "{count} integrations",
    "integrationsUnlimited": "Unlimited integrations",
    "database": "Database & SSH access",
    "api": "API access",
    "team": "{count} team members",
    "support": {
      "community": "Community support",
      "email": "Email support",
      "priority": "Priority support",
      "dedicated": "Dedicated support"
    }
  },
  
  "comparison": {
    "title": "Compare Plans",
    "feature": "Feature",
    "included": "✓",
    "notIncluded": "—"
  },
  
  "faq": {
    "title": "Frequently Asked Questions",
    "questions": {
      "q1": {
        "q": "Can I change plans later?",
        "a": "Yes, you can upgrade or downgrade your plan at any time. Changes take effect immediately."
      },
      "q2": {
        "q": "What payment methods do you accept?",
        "a": "We accept all major credit cards, debit cards, and UPI payments."
      },
      "q3": {
        "q": "Is there a free trial?",
        "a": "Yes, our Free plan lets you try AgentForge with no credit card required."
      },
      "q4": {
        "q": "Can I cancel anytime?",
        "a": "Yes, you can cancel your subscription at any time. You'll have access until the end of your billing period."
      }
    }
  }
}
```

### 3.11 Landing Page (`landing.json`)

```json
{
  "hero": {
    "title": "Your AI team that knows YOUR stuff",
    "subtitle": "Create personalized AI agents with access to your documents, databases, and services. No coding required.",
    "cta": "Get Started Free",
    "secondary": "View Pricing",
    "demo": "Watch Demo"
  },
  
  "features": {
    "title": "Everything you need to build powerful AI agents",
    "subtitle": "From simple chatbots to complex automated workflows",
    
    "list": {
      "customAgents": {
        "title": "Custom AI Agents",
        "description": "Create agents tailored to your needs with specific knowledge and capabilities"
      },
      "knowledgeBase": {
        "title": "Knowledge Base",
        "description": "Upload documents and connect data sources. Your agents search and cite sources."
      },
      "integrations": {
        "title": "Powerful Integrations",
        "description": "Connect calendars, databases, APIs, and more. Let agents take actions for you."
      },
      "multilingual": {
        "title": "Hindi & Regional Languages",
        "description": "Chat in Hindi, English, or mix both. Perfect for Indian users."
      },
      "prebuilt": {
        "title": "Pre-built Templates",
        "description": "Start instantly with ready-made agents for common tasks"
      },
      "secure": {
        "title": "Secure & Private",
        "description": "Your data is encrypted and isolated. You control access completely."
      }
    }
  },
  
  "agents": {
    "title": "Pre-built Agents",
    "subtitle": "Start with ready-made agents for common tasks",
    "viewAll": "View All Templates"
  },
  
  "howItWorks": {
    "title": "How It Works",
    "step1": {
      "title": "Upload Your Knowledge",
      "description": "Add documents, connect databases, or link APIs"
    },
    "step2": {
      "title": "Create an Agent",
      "description": "Define personality, give access to data and tools"
    },
    "step3": {
      "title": "Chat & Automate",
      "description": "Ask questions, get insights, automate workflows"
    }
  },
  
  "testimonials": {
    "title": "What Our Users Say",
    "cta": "Join 1000+ users"
  },
  
  "cta": {
    "title": "Ready to build your AI team?",
    "subtitle": "Start free, no credit card required",
    "button": "Get Started Free"
  },
  
  "footer": {
    "product": "Product",
    "company": "Company",
    "resources": "Resources",
    "legal": "Legal",
    "links": {
      "features": "Features",
      "pricing": "Pricing",
      "agents": "Pre-built Agents",
      "docs": "Documentation",
      "about": "About",
      "blog": "Blog",
      "careers": "Careers",
      "support": "Support",
      "terms": "Terms of Service",
      "privacy": "Privacy Policy",
      "security": "Security"
    },
    "copyright": "© {year} AgentForge. All rights reserved.",
    "language": "Language"
  }
}
```

### 3.12 Errors (`errors.json`)

```json
{
  "notFound": {
    "title": "Page Not Found",
    "description": "The page you're looking for doesn't exist or has been moved.",
    "action": "Go to Dashboard"
  },
  
  "serverError": {
    "title": "Something Went Wrong",
    "description": "We're sorry, something went wrong on our end. Please try again later.",
    "action": "Try Again"
  },
  
  "unauthorized": {
    "title": "Unauthorized",
    "description": "You don't have permission to access this page.",
    "action": "Go Back"
  },
  
  "quotaExceeded": {
    "title": "Quota Exceeded",
    "description": "You've reached your {resource} limit for this month.",
    "action": "Upgrade Plan"
  },
  
  "maintenance": {
    "title": "Scheduled Maintenance",
    "description": "We're performing scheduled maintenance. We'll be back soon!",
    "estimatedTime": "Estimated time: {time}"
  },
  
  "api": {
    "networkError": "Network error. Please check your connection.",
    "timeout": "Request timed out. Please try again.",
    "invalidInput": "Invalid input. Please check your data.",
    "serverError": "Server error. Please try again later.",
    "unauthorized": "Authentication failed. Please sign in again.",
    "forbidden": "You don't have permission to perform this action.",
    "notFound": "Resource not found.",
    "conflict": "This action conflicts with existing data.",
    "tooManyRequests": "Too many requests. Please slow down."
  },
  
  "validation": {
    "required": "This field is required",
    "email": "Please enter a valid email address",
    "url": "Please enter a valid URL",
    "minLength": "Must be at least {min} characters",
    "maxLength": "Must be no more than {max} characters",
    "number": "Must be a number",
    "positive": "Must be a positive number",
    "integer": "Must be a whole number",
    "passwordMismatch": "Passwords don't match",
    "invalidFile": "Invalid file type",
    "fileTooLarge": "File is too large (max: {max})",
    "tooManyFiles": "Too many files (max: {max})"
  }
}
```

### 3.13 Tools (`tools.json`)

```json
{
  "pdfExtract": {
    "name": "PDF Extract",
    "description": "Extract text and tables from PDF documents",
    "params": {
      "file": "PDF file",
      "pages": "Page range (optional)"
    }
  },
  
  "csvParse": {
    "name": "CSV Parser",
    "description": "Parse and analyze CSV/Excel files",
    "params": {
      "file": "CSV or Excel file"
    }
  },
  
  "webSearch": {
    "name": "Web Search",
    "description": "Search the web for current information",
    "params": {
      "query": "Search query"
    }
  },
  
  "summarize": {
    "name": "Summarize",
    "description": "Summarize long text into key points",
    "params": {
      "text": "Text to summarize",
      "maxLength": "Maximum length"
    }
  },
  
  "translate": {
    "name": "Translate",
    "description": "Translate text between languages",
    "params": {
      "text": "Text to translate",
      "from": "Source language",
      "to": "Target language"
    }
  },
  
  "calculate": {
    "name": "Calculator",
    "description": "Perform mathematical calculations",
    "params": {
      "expression": "Mathematical expression"
    }
  },
  
  "generateChart": {
    "name": "Generate Chart",
    "description": "Create visualizations from data",
    "params": {
      "data": "Data to visualize",
      "type": "Chart type"
    }
  },
  
  "exportPdf": {
    "name": "Export to PDF",
    "description": "Generate PDF documents",
    "params": {
      "content": "Content to export"
    }
  },
  
  "gcalListEvents": {
    "name": "List Calendar Events",
    "description": "List events from Google Calendar",
    "params": {
      "startDate": "Start date",
      "endDate": "End date"
    },
    "requiresIntegration": "Google Calendar"
  },
  
  "gcalCreateEvent": {
    "name": "Create Calendar Event",
    "description": "Add new event to Google Calendar",
    "params": {
      "title": "Event title",
      "date": "Date and time",
      "duration": "Duration"
    },
    "requiresIntegration": "Google Calendar"
  },
  
  "dbQuery": {
    "name": "Database Query",
    "description": "Run read-only SQL queries on connected databases",
    "params": {
      "query": "SQL query"
    },
    "requiresIntegration": "Database",
    "requiresPro": true
  },
  
  "apiCall": {
    "name": "API Call",
    "description": "Call custom REST APIs",
    "params": {
      "method": "HTTP method",
      "endpoint": "API endpoint",
      "data": "Request data"
    },
    "requiresIntegration": "Custom API"
  },
  
  "sshExecute": {
    "name": "SSH Execute",
    "description": "Run commands on SSH servers (requires approval)",
    "params": {
      "command": "Command to execute"
    },
    "requiresIntegration": "SSH Server",
    "requiresPro": true,
    "requiresApproval": true
  }
}
```

---

## 4. Implementation Guide

### 4.1 Setup (next-intl)

#### Installation

```bash
npm install next-intl
```

#### Configuration

```typescript
// i18n.ts
import { getRequestConfig } from 'next-intl/server';

export default getRequestConfig(async ({ locale }) => ({
  messages: (await import(`./messages/${locale}/common.json`)).default,
  timeZone: 'Asia/Kolkata',
  now: new Date()
}));
```

```typescript
// middleware.ts
import createMiddleware from 'next-intl/middleware';

export default createMiddleware({
  locales: ['en', 'hi'],
  defaultLocale: 'en',
  localePrefix: 'as-needed' // Don't show /en in URL
});

export const config = {
  matcher: ['/((?!api|_next|.*\\..*).*)']
};
```

```typescript
// next.config.js
const withNextIntl = require('next-intl/plugin')('./i18n.ts');

module.exports = withNextIntl({
  // Your Next.js config
});
```

### 4.2 Usage in Components

#### Basic Translation

```tsx
import { useTranslations } from 'next-intl';

export function Dashboard() {
  const t = useTranslations('dashboard');
  
  return (
    <div>
      <h1>{t('title')}</h1>
      <p>{t('welcome', { name: user.name })}</p>
    </div>
  );
}
```

#### Multiple Namespaces

```tsx
export function AgentBuilder() {
  const tCommon = useTranslations('common');
  const tAgents = useTranslations('agents.builder');
  
  return (
    <form>
      <Input label={tAgents('basic.name')} />
      <Button>{tCommon('buttons.save')}</Button>
    </form>
  );
}
```

#### Pluralization

```tsx
const t = useTranslations('dashboard');

// messages/en.json:
// "agentCount": "{count, plural, =0 {No agents} =1 {1 agent} other {# agents}}"

<p>{t('agentCount', { count: agents.length })}</p>
```

#### Rich Text

```tsx
const t = useTranslations('auth.signup');

// messages/en.json:
// "terms": "By signing up, you agree to our <terms>Terms</terms> and <privacy>Privacy Policy</privacy>"

<p>
  {t.rich('terms', {
    terms: (chunks) => <a href="/terms">{chunks}</a>,
    privacy: (chunks) => <a href="/privacy">{chunks}</a>
  })}
</p>
```

#### Date & Number Formatting

```tsx
import { useFormatter } from 'next-intl';

export function FileCard({ file }: FileCardProps) {
  const format = useFormatter();
  
  return (
    <div>
      <p>{format.dateTime(file.createdAt, { dateStyle: 'medium' })}</p>
      <p>{format.number(file.size, { style: 'unit', unit: 'megabyte' })}</p>
    </div>
  );
}
```

### 4.3 Language Switcher

```tsx
'use client';

import { useLocale } from 'next-intl';
import { useRouter, usePathname } from 'next/navigation';

const languages = [
  { code: 'en', label: 'English' },
  { code: 'hi', label: 'हिंदी' }
];

export function LanguageToggle() {
  const locale = useLocale();
  const router = useRouter();
  const pathname = usePathname();
  
  const switchLanguage = (newLocale: string) => {
    // Update URL
    const newPath = pathname.replace(`/${locale}`, `/${newLocale}`);
    router.push(newPath);
    
    // Update user preference in DB
    updateUserLanguage(newLocale);
  };
  
  return (
    <Select
      value={locale}
      onChange={switchLanguage}
      options={languages.map(lang => ({
        value: lang.code,
        label: lang.label
      }))}
    />
  );
}
```

### 4.4 Server Components

```tsx
// app/[locale]/dashboard/page.tsx
import { getTranslations } from 'next-intl/server';

export default async function DashboardPage() {
  const t = await getTranslations('dashboard');
  
  return (
    <div>
      <h1>{t('title')}</h1>
    </div>
  );
}
```

### 4.5 Fallback Behavior

```typescript
// i18n.ts
export default getRequestConfig(async ({ locale }) => {
  const messages = {
    ...(await import(`./messages/en/common.json`)).default, // English fallback
    ...(await import(`./messages/${locale}/common.json`)).default // Requested locale
  };
  
  return { messages };
});
```

**Fallback rules:**
1. If key missing in selected language → use English
2. If entire namespace missing → use English namespace
3. If translation file missing → show warning in dev, use key in production

### 4.6 Loading Namespaces

#### Static Loading (Recommended)

```typescript
// Load all namespaces at once
export default getRequestConfig(async ({ locale }) => ({
  messages: {
    common: (await import(`./messages/${locale}/common.json`)).default,
    navigation: (await import(`./messages/${locale}/navigation.json`)).default,
    dashboard: (await import(`./messages/${locale}/dashboard.json`)).default,
    agents: (await import(`./messages/${locale}/agents.json`)).default,
    chat: (await import(`./messages/${locale}/chat.json`)).default,
    files: (await import(`./messages/${locale}/files.json`)).default,
    integrations: (await import(`./messages/${locale}/integrations.json`)).default,
    settings: (await import(`./messages/${locale}/settings.json`)).default,
    pricing: (await import(`./messages/${locale}/pricing.json`)).default,
    landing: (await import(`./messages/${locale}/landing.json`)).default,
    errors: (await import(`./messages/${locale}/errors.json`)).default,
    tools: (await import(`./messages/${locale}/tools.json`)).default,
  }
}));
```

#### Dynamic Loading (For Large Apps)

```typescript
// Only load needed namespace
import { getMessages } from 'next-intl/server';

const messages = await getMessages();
const dashboardMessages = messages.dashboard;
```

### 4.7 Type Safety

```typescript
// types/translations.ts
import en from '@/messages/en/common.json';

type Messages = typeof en;

declare global {
  interface IntlMessages extends Messages {}
}
```

Now TypeScript will autocomplete translation keys!

---

## 5. Hindi Translations (50 Most Important Strings)

### 5.1 Core UI Elements

```json
{
  "common.buttons.save": "सहेजें",
  "common.buttons.cancel": "रद्द करें",
  "common.buttons.delete": "हटाएं",
  "common.buttons.edit": "संपादित करें",
  "common.buttons.create": "बनाएं",
  "common.buttons.search": "खोजें",
  "common.buttons.upload": "अपलोड करें",
  "common.buttons.download": "डाउनलोड करें",
  "common.buttons.back": "वापस जाएं",
  "common.buttons.next": "आगे बढ़ें",
  "common.buttons.loading": "लोड हो रहा है...",
  
  "common.messages.saved": "सफलतापूर्वक सहेजा गया",
  "common.messages.deleted": "सफलतापूर्वक हटाया गया",
  "common.messages.tryAgain": "कुछ गलत हो गया। कृपया पुनः प्रयास करें।",
  "common.messages.confirm": "क्या आप निश्चित हैं?",
  "common.messages.cannotUndo": "इस क्रिया को पूर्ववत नहीं किया जा सकता।"
}
```

### 5.2 Navigation

```json
{
  "navigation.main.dashboard": "डैशबोर्ड",
  "navigation.main.chat": "चैट",
  "navigation.main.agents": "मेरे एजेंट",
  "navigation.main.files": "फ़ाइलें",
  "navigation.main.integrations": "एकीकरण",
  "navigation.main.settings": "सेटिंग्स",
  "navigation.user.logout": "लॉग आउट"
}
```

### 5.3 Authentication

```json
{
  "auth.login.title": "वापसी पर स्वागत है",
  "auth.signup.title": "शुरू करें",
  "auth.onboarding.welcome.title": "AgentForge में आपका स्वागत है!",
  "auth.onboarding.workspace.title": "अपना वर्कस्पेस बनाएं"
}
```

### 5.4 Dashboard

```json
{
  "dashboard.title": "डैशबोर्ड",
  "dashboard.welcome": "वापसी पर स्वागत है, {name}!",
  "dashboard.quickActions.title": "त्वरित क्रियाएं",
  "dashboard.quickActions.newChat": "नई चैट",
  "dashboard.quickActions.createAgent": "एजेंट बनाएं",
  "dashboard.quickActions.uploadFiles": "फ़ाइलें अपलोड करें",
  "dashboard.recentChats.title": "हाल की चैट",
  "dashboard.recentChats.empty": "कोई हालिया चैट नहीं। बातचीत शुरू करें!"
}
```

### 5.5 Agents

```json
{
  "agents.list.title": "मेरे एजेंट",
  "agents.list.createButton": "एजेंट बनाएं",
  "agents.list.empty.title": "अभी तक कोई एजेंट नहीं",
  "agents.list.empty.description": "शुरू करने के लिए अपना पहला एजेंट बनाएं",
  "agents.templates.title": "पूर्व-निर्मित एजेंट टेम्पलेट",
  "agents.builder.titleNew": "नया एजेंट बनाएं",
  "agents.builder.basic.name": "एजेंट का नाम",
  "agents.builder.prompt.label": "सिस्टम प्रॉम्प्ट",
  "agents.builder.actions.save": "एजेंट सहेजें"
}
```

### 5.6 Chat

```json
{
  "chat.input.placeholder": "एक संदेश लिखें...",
  "chat.input.send": "भेजें",
  "chat.messages.typing": "{agentName} टाइप कर रहा है...",
  "chat.empty.title": "बातचीत शुरू करें",
  "chat.sessions.title": "चैट इतिहास"
}
```

### 5.7 Files

```json
{
  "files.title": "फ़ाइलें",
  "files.uploadButton": "फ़ाइलें अपलोड करें",
  "files.upload.dragDrop": "फ़ाइलों को यहां खींचें और छोड़ें",
  "files.list.empty.title": "अभी तक कोई फ़ाइल नहीं"
}
```

### 5.8 Settings

```json
{
  "settings.title": "सेटिंग्स",
  "settings.tabs.profile": "प्रोफ़ाइल",
  "settings.tabs.preferences": "प्राथमिकताएं",
  "settings.tabs.billing": "बिलिंग",
  "settings.profile.name": "पूरा नाम",
  "settings.profile.save": "परिवर्तन सहेजें"
}
```

### 5.9 Pricing

```json
{
  "pricing.title": "मूल्य निर्धारण",
  "pricing.plans.free.name": "मुफ़्त",
  "pricing.plans.free.cta": "शुरू करें",
  "pricing.plans.starter.name": "स्टार्टर",
  "pricing.plans.starter.cta": "स्टार्टर में अपग्रेड करें",
  "pricing.features.messagesUnlimited": "असीमित संदेश"
}
```

### 5.10 Errors

```json
{
  "errors.notFound.title": "पृष्ठ नहीं मिला",
  "errors.serverError.title": "कुछ गलत हो गया",
  "errors.api.networkError": "नेटवर्क त्रुटि। कृपया अपना कनेक्शन जांचें।"
}
```

---

## 6. AI Response Language

### 6.1 How It Works

#### User Language Preference
- Stored in `users.language` column (default: `en`)
- Changeable in Settings → Preferences
- Persists across sessions

#### Agent Language Preference
- Each agent has `language` field (default: inherits from user)
- Options: `en`, `hi`, or `auto` (detect from user message)
- Set during agent creation/editing

#### Per-Chat Override
- User can override language for specific chat session
- Language selector in chat header
- Overrides agent's default language

### 6.2 System Prompt Language Injection

When a message is sent to an agent, the system automatically injects language instructions:

```python
# Backend: chat_service.py

def build_system_prompt(agent: Agent, chat_language: str) -> str:
    base_prompt = agent.system_prompt
    
    language_instructions = {
        'en': "Always respond in English.",
        'hi': "हमेशा हिंदी में उत्तर दें। (Always respond in Hindi.)",
        'auto': "Respond in the same language the user writes in."
    }
    
    lang_instruction = language_instructions.get(chat_language, language_instructions['en'])
    
    return f"{base_prompt}\n\nLanguage instruction: {lang_instruction}"
```

### 6.3 Language Detection (Auto Mode)

If agent language is set to `auto`, detect language from user's message:

```python
from langdetect import detect

def detect_user_language(message: str) -> str:
    try:
        detected = detect(message)
        
        # Map detected language to supported languages
        language_map = {
            'en': 'en',
            'hi': 'hi',
            'ta': 'ta',
            'te': 'te',
            'bn': 'bn',
            # Add more mappings
        }
        
        return language_map.get(detected, 'en')
    except:
        return 'en'  # Default to English if detection fails
```

### 6.4 UI Implementation

```tsx
// components/ChatHeader.tsx
export function ChatHeader({ agent, session }: ChatHeaderProps) {
  const [chatLanguage, setChatLanguage] = useState(agent.language);
  
  const updateChatLanguage = async (newLanguage: string) => {
    setChatLanguage(newLanguage);
    
    // Persist to session
    await fetch(`/api/chat/sessions/${session.id}`, {
      method: 'PATCH',
      body: JSON.stringify({ language: newLanguage })
    });
  };
  
  return (
    <div className="chat-header">
      <div className="agent-info">
        <Avatar src={agent.avatar} />
        <span>{agent.name}</span>
      </div>
      
      <LanguageToggle
        value={chatLanguage}
        onChange={updateChatLanguage}
        languages={[
          { code: 'en', label: 'English' },
          { code: 'hi', label: 'हिंदी' },
          { code: 'auto', label: 'Auto-detect' }
        ]}
      />
    </div>
  );
}
```

### 6.5 Agent Builder Language Selection

```tsx
// components/AgentBuilder.tsx
export function AgentBuilder({ agent, onSave }: AgentBuilderProps) {
  const t = useTranslations('agents.builder');
  const [language, setLanguage] = useState(agent?.language || 'en');
  
  return (
    <form onSubmit={handleSubmit}>
      {/* ... other fields ... */}
      
      <Select
        label={t('basic.language')}
        value={language}
        onChange={setLanguage}
        options={[
          { value: 'en', label: 'English' },
          { value: 'hi', label: 'हिंदी (Hindi)' },
          { value: 'auto', label: 'Auto-detect from user' }
        ]}
        helperText={t('basic.languageHelp')}
      />
      
      <Button type="submit">{t('actions.save')}</Button>
    </form>
  );
}
```

### 6.6 Example System Prompts

#### English Agent
```
You are a helpful finance assistant that helps users manage their expenses and budgets.

Language instruction: Always respond in English.
```

#### Hindi Agent
```
आप एक सहायक वित्त सहायक हैं जो उपयोगकर्ताओं को उनके खर्चों और बजट का प्रबंधन करने में मदद करते हैं।

Language instruction: हमेशा हिंदी में उत्तर दें। (Always respond in Hindi.)
```

#### Auto-detect Agent
```
You are a helpful finance assistant that helps users manage their expenses and budgets.

Language instruction: Respond in the same language the user writes in.
```

### 6.7 Mixed Language Support

Allow users to mix languages in same conversation:

```typescript
// Backend tracks last user message language
interface ChatSession {
  id: string;
  agentId: string;
  defaultLanguage: string;  // Agent's default
  lastUserLanguage?: string; // Detected from last message
}

// Use lastUserLanguage for next response if agent is in auto mode
```

---

## 7. Translation Workflow

### 7.1 Adding New Strings

1. **Add to English first:**
   ```json
   // messages/en/agents.json
   {
     "newFeature": {
       "title": "New Feature",
       "description": "This is a new feature"
     }
   }
   ```

2. **Use in component:**
   ```tsx
   const t = useTranslations('agents');
   <h1>{t('newFeature.title')}</h1>
   ```

3. **Add translations:**
   ```json
   // messages/hi/agents.json
   {
     "newFeature": {
       "title": "नई सुविधा",
       "description": "यह एक नई सुविधा है"
     }
   }
   ```

### 7.2 Translation Checklist

Before deploying:
- [ ] All English strings have Hindi translations
- [ ] Pluralization rules work correctly
- [ ] Date/time formats tested in all locales
- [ ] Number formats tested (currency, units)
- [ ] RTL support tested (if applicable)
- [ ] Text doesn't overflow in UI
- [ ] Keyboard shortcuts still work
- [ ] Screen readers tested

### 7.3 Working with Translators

**Export for translation:**
```bash
# Generate translation template
npm run i18n:extract

# Outputs: messages/template.json (all keys with English values)
```

**Import translations:**
```bash
# Translator sends back translated file
# Place in messages/hi/
# Validate format
npm run i18n:validate
```

**Translation tools:**
- Use [i18n Ally VS Code extension](https://marketplace.visualstudio.com/items?itemName=Lokalise.i18n-ally) for in-editor translation
- Or use Lokalise/Crowdin for professional translation management

### 7.4 Missing Translation Detection

```typescript
// middleware.ts
export default createMiddleware({
  locales: ['en', 'hi'],
  defaultLocale: 'en',
  
  // In development, show warning for missing translations
  onError: (error) => {
    if (process.env.NODE_ENV === 'development') {
      console.warn('Translation missing:', error.message);
    }
  },
  
  // Return key if translation missing
  getMessageFallback: ({ namespace, key, error }) => {
    return key;
  }
});
```

---

## 8. Date & Number Formatting

### 8.1 Dates

```tsx
import { useFormatter } from 'next-intl';

export function FileCard({ file }: FileCardProps) {
  const format = useFormatter();
  
  return (
    <div>
      {/* Short: "12/2/26" */}
      <p>{format.dateTime(file.createdAt, { dateStyle: 'short' })}</p>
      
      {/* Medium: "Feb 12, 2026" (en) or "12 फ़र॰ 2026" (hi) */}
      <p>{format.dateTime(file.createdAt, { dateStyle: 'medium' })}</p>
      
      {/* Long: "February 12, 2026" */}
      <p>{format.dateTime(file.createdAt, { dateStyle: 'long' })}</p>
      
      {/* Relative: "2 days ago" or "2 दिन पहले" */}
      <p>{format.relativeTime(file.createdAt)}</p>
      
      {/* Custom format */}
      <p>
        {format.dateTime(file.createdAt, {
          year: 'numeric',
          month: 'long',
          day: 'numeric',
          hour: '2-digit',
          minute: '2-digit'
        })}
      </p>
    </div>
  );
}
```

### 8.2 Numbers & Currency

```tsx
export function PricingCard({ plan }: PricingCardProps) {
  const format = useFormatter();
  
  return (
    <div>
      {/* Currency: "₹499" (en) or "₹499" (hi) */}
      <p>{format.number(plan.price, {
        style: 'currency',
        currency: 'INR'
      })}</p>
      
      {/* File size: "2.5 MB" */}
      <p>{format.number(file.size / 1024 / 1024, {
        style: 'unit',
        unit: 'megabyte',
        maximumFractionDigits: 1
      })}</p>
      
      {/* Percentage: "75%" */}
      <p>{format.number(0.75, { style: 'percent' })}</p>
      
      {/* Thousands separator: "10,000" (en) or "10,000" (hi) */}
      <p>{format.number(10000)}</p>
    </div>
  );
}
```

---

## 9. RTL Support (Future)

When adding RTL languages (Arabic, Urdu), configure:

```typescript
// middleware.ts
const rtlLocales = ['ar', 'ur'];

export default createMiddleware({
  locales: ['en', 'hi', 'ar', 'ur'],
  defaultLocale: 'en',
  
  localeDetection: {
    cookieName: 'locale',
    rtlCookieName: 'dir'
  }
});
```

```css
/* globals.css */
[dir='rtl'] {
  direction: rtl;
}

[dir='rtl'] .sidebar {
  left: auto;
  right: 0;
}

[dir='rtl'] .chat-bubble-user {
  margin-left: 0;
  margin-right: auto;
}
```

---

## 10. Testing Translations

### 10.1 Unit Tests

```tsx
import { render, screen } from '@testing-library/react';
import { NextIntlClientProvider } from 'next-intl';
import messages from '@/messages/en/dashboard.json';

describe('Dashboard', () => {
  it('renders in English', () => {
    render(
      <NextIntlClientProvider locale="en" messages={{ dashboard: messages }}>
        <Dashboard />
      </NextIntlClientProvider>
    );
    
    expect(screen.getByText('Dashboard')).toBeInTheDocument();
  });
  
  it('renders in Hindi', () => {
    const hiMessages = require('@/messages/hi/dashboard.json');
    
    render(
      <NextIntlClientProvider locale="hi" messages={{ dashboard: hiMessages }}>
        <Dashboard />
      </NextIntlClientProvider>
    );
    
    expect(screen.getByText('डैशबोर्ड')).toBeInTheDocument();
  });
});
```

### 10.2 E2E Tests

```typescript
// e2e/i18n.spec.ts
import { test, expect } from '@playwright/test';

test('switch language', async ({ page }) => {
  await page.goto('/dashboard');
  
  // Check English
  await expect(page.locator('h1')).toHaveText('Dashboard');
  
  // Switch to Hindi
  await page.click('[data-testid="language-toggle"]');
  await page.click('[data-value="hi"]');
  
  // Check Hindi
  await expect(page.locator('h1')).toHaveText('डैशबोर्ड');
  
  // Verify persistence
  await page.reload();
  await expect(page.locator('h1')).toHaveText('डैशबोर्ड');
});
```

---

## 11. Translation Completion Status

### 11.1 Phase 1 (MVP Launch)

| Namespace | English | Hindi | Status |
|-----------|---------|-------|--------|
| common | 100% | 100% | ✅ Complete |
| navigation | 100% | 100% | ✅ Complete |
| auth | 100% | 100% | ✅ Complete |
| dashboard | 100% | 100% | ✅ Complete |
| agents | 100% | 80% | 🟡 In Progress |
| chat | 100% | 100% | ✅ Complete |
| files | 100% | 70% | 🟡 In Progress |
| integrations | 100% | 60% | 🟡 In Progress |
| settings | 100% | 80% | 🟡 In Progress |
| pricing | 100% | 100% | ✅ Complete |
| landing | 100% | 100% | ✅ Complete |
| errors | 100% | 100% | ✅ Complete |
| tools | 100% | 50% | 🟡 In Progress |

**Target for MVP:** 100% completion for all namespaces in EN and HI

### 11.2 Phase 2+ Languages

| Language | Target Phase | Estimated Effort |
|----------|--------------|------------------|
| Tamil | Phase 2 | 2 weeks |
| Telugu | Phase 2 | 2 weeks |
| Bengali | Phase 2 | 2 weeks |
| Marathi | Phase 3 | 2 weeks |
| Gujarati | Phase 3 | 2 weeks |

---

## 12. Best Practices

### 12.1 Translation Keys

✅ **Do:**
- Use descriptive, hierarchical keys: `agents.builder.basic.name`
- Group related strings: `common.buttons.*`, `common.labels.*`
- Use consistent naming: `*Button`, `*Title`, `*Description`

❌ **Don't:**
- Use generic keys: `text1`, `label2`
- Mix namespaces: Don't put agent strings in `common.json`
- Hardcode strings in components

### 12.2 Pluralization

```json
{
  "agentCount": {
    "zero": "No agents",
    "one": "1 agent",
    "other": "{count} agents"
  }
}
```

### 12.3 Variables

```json
{
  "welcome": "Welcome back, {name}!",
  "usage": "You've used {used} of {limit} messages"
}
```

### 12.4 Keep Translations Short

UI space is limited. Prefer concise translations:

```json
{
  "good": "Save",
  "bad": "Save all changes to this agent"
}
```

### 12.5 Context for Translators

Add comments in translation files:

```json
{
  // Button text for creating a new agent
  "createButton": "Create Agent",
  
  // Shown when user has no agents yet
  "empty.title": "No agents yet"
}
```

---

## 13. Summary

This i18n specification covers:

✅ **Supported languages:** English (default), Hindi (primary), 6 future languages  
✅ **Translation file structure:** 12 namespaces organized by feature  
✅ **Complete translation keys:** ~500+ strings covering every page and component  
✅ **Implementation:** next-intl with App Router, type safety, fallback behavior  
✅ **Hindi translations:** 50+ most important strings translated  
✅ **AI response language:** Per-agent language preference, per-chat override, auto-detection  
✅ **Date/number formatting:** Locale-aware formatting  
✅ **Translation workflow:** For developers and professional translators  
✅ **Testing strategy:** Unit and E2E tests for i18n

**Next steps:**
1. Complete Hindi translations for remaining namespaces
2. Implement language switcher in UI
3. Test with native Hindi speakers
4. Plan Phase 2 language expansion

---

**Document Status:** Complete v1.0  
**Ready for:** Translation, development, handoff to translators  
**Last Updated:** February 12, 2026
