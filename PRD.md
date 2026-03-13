# AgentForge - Product Requirements Document

**Version:** 1.0
**Date:** February 12, 2026
**Author:** Abhishek Paul
**Domain:** agentforge.com

---

## Vision

**"Your AI team that knows YOUR stuff."**

AgentForge is a platform where users create personalized AI agents with access to their documents, databases, APIs, and services. Unlike generic chatbots, AgentForge agents understand your context and can take actions on your behalf.

---

## Problem Statement

1. **Generic AI is generic** — ChatGPT doesn't know your business, your docs, your systems
2. **RAG tools are technical** — "Vector databases" means nothing to normal users
3. **Integration is painful** — Connecting AI to your calendar/database requires developers
4. **No regional language support** — Indian users underserved

---

## Solution

A platform where anyone can:
- Upload documents and organize them
- Create custom AI agents with specific knowledge and capabilities
- Connect integrations (Calendar, Database, APIs)
- Use pre-built agents for common tasks
- Chat in Hindi/English/Regional languages

---

## Target Users

### Primary: Indian Solopreneurs & SMBs
- Freelancers, consultants, small business owners
- Need AI but can't afford/build custom solutions
- Value regional language support

### Secondary: Power Users / Developers
- Want to build custom agents with integrations
- API access for embedding agents

### Tertiary: Teams
- Shared workspaces, shared agents
- Knowledge management

---

## Core Features

### 1. General Chat
- No setup required
- Powered by Claude Sonnet 4.5 (Bedrock)
- Hindi/English/Regional language support
- Basic file upload and analysis

### 2. Workspaces
- User creates workspace (account)
- Organize files into folders
- Files are vectorized for RAG

### 3. Custom Agents
Users create agents with:

| Setting | Description |
|---------|-------------|
| Name | "My Finance Assistant" |
| Avatar | Emoji or image |
| System Prompt | Personality and instructions |
| Folder Access | Which folders agent can search |
| Integrations | Connected services |
| Tools | Enabled capabilities |
| Language | Primary response language |

### 4. Integrations

**Phase 1 (MVP):**
| Integration | Type | OAuth/Manual |
|-------------|------|--------------|
| File Upload | Data | Manual |
| Google Drive | Data | OAuth |
| Google Calendar | Read/Write | OAuth |
| Web Search | Read | Built-in |

**Phase 2:**
| Integration | Type | OAuth/Manual |
|-------------|------|--------------|
| PostgreSQL | Read | Manual (connection string) |
| MySQL | Read | Manual |
| REST API | Read/Write | Manual (endpoint + auth) |
| Notion | Read/Write | OAuth |
| Google Sheets | Read/Write | OAuth |

**Phase 3:**
| Integration | Type | Notes |
|-------------|------|-------|
| SSH Server | Execute | Requires approval flow |
| Slack | Read/Write | OAuth |
| WhatsApp | Read/Write | Business API |
| Email (Gmail) | Read/Write | OAuth |

### 5. Pre-built Agent Library

**Launch agents:**
| Agent | Description | Tools |
|-------|-------------|-------|
| 📄 PDF Analyzer | Extract, summarize, Q&A | pdf_extract, summarize |
| 🗣️ Hindi Assistant | Chat in Hindi, translate | translate, tts |
| 📊 Data Analyst | CSV/Excel analysis | csv_parse, chart_gen |
| 📝 Doc Creator | Generate docs/reports | doc_gen, export_pdf |
| 🔍 Web Researcher | Search and summarize | web_search, summarize |
| 💰 Invoice Reader | Extract invoice data | pdf_extract, ocr |

**Phase 2 agents:**
| Agent | Description | Tools |
|-------|-------------|-------|
| 📅 Calendar Assistant | Schedule, reminders | gcal_read, gcal_write |
| 📧 Email Drafter | Write emails in your style | email_draft |
| 🧮 Finance Helper | Expense analysis | csv_parse, calculate |
| 📋 Meeting Notes | Summarize transcripts | transcribe, summarize |

### 6. Tool System

Agents have access to tools (functions they can call):

```python
# Example tool definition
{
    "name": "pdf_extract",
    "description": "Extract text and tables from PDF",
    "parameters": {
        "file_id": "string",
        "pages": "string (optional, e.g., '1-5')"
    }
}
```

**Core tools:**
- `pdf_extract` - Extract PDF content
- `csv_parse` - Parse CSV/Excel
- `web_search` - Search the web
- `summarize` - Summarize text
- `translate` - Translate text
- `calculate` - Math calculations
- `generate_chart` - Create visualizations
- `export_pdf` - Generate PDF document

**Integration tools (when connected):**
- `gcal_list_events` - List calendar events
- `gcal_create_event` - Create calendar event
- `db_query` - Run read-only SQL query
- `api_call` - Call custom API endpoint
- `ssh_execute` - Run SSH command (with approval)

---

## Technical Architecture

### Stack

| Layer | Technology |
|-------|------------|
| Frontend | Next.js 15, TailwindCSS, shadcn/ui |
| Backend | FastAPI (Python) |
| Database | PostgreSQL (Supabase or RDS) |
| Vector DB | Qdrant Cloud |
| LLM | AWS Bedrock (Claude Sonnet 4.5) |
| Storage | AWS S3 |
| Auth | Clerk |
| Payments | Stripe |
| Hosting | Vercel (FE) + AWS ECS (BE) |

### System Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                         FRONTEND                              │
│                    Next.js + TailwindCSS                      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐ │
│  │  Chat UI │ │  Agent   │ │  Files   │ │  Integrations    │ │
│  │          │ │  Builder │ │  Manager │ │  Dashboard       │ │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘ │
└────────────────────────────┬─────────────────────────────────┘
                             │ REST + WebSocket (streaming)
┌────────────────────────────▼─────────────────────────────────┐
│                         BACKEND                               │
│                         FastAPI                               │
├──────────────┬──────────────┬──────────────┬─────────────────┤
│ Auth         │ Workspaces   │ Agents       │ Chat            │
│ (Clerk JWT)  │ CRUD         │ CRUD         │ + Streaming     │
├──────────────┴──────────────┴──────────────┴─────────────────┤
│                      CORE ENGINE                              │
│  ┌─────────────────┐  ┌─────────────────┐  ┌───────────────┐ │
│  │  Chat Service   │  │  RAG Service    │  │ Tool Registry │ │
│  │  (orchestrates) │  │  (retrieval)    │  │ (execution)   │ │
│  └────────┬────────┘  └────────┬────────┘  └───────┬───────┘ │
│           │                    │                    │         │
│  ┌────────▼────────┐  ┌────────▼────────┐  ┌───────▼───────┐ │
│  │ Bedrock Client  │  │     Qdrant      │  │  Integration  │ │
│  │ (Sonnet 4.5)    │  │   (per-user NS) │  │    Layer      │ │
│  └─────────────────┘  └─────────────────┘  └───────────────┘ │
└──────────────────────────────────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────┐
│                    INTEGRATION LAYER                          │
│  ┌───────────┐ ┌───────────┐ ┌───────────┐ ┌───────────────┐ │
│  │  OAuth    │ │ Database  │ │  Custom   │ │     SSH       │ │
│  │  Tokens   │ │  Proxy    │ │  APIs     │ │   Tunnel      │ │
│  │ (Google)  │ │ (pg/mysql)│ │ (REST)    │ │  (optional)   │ │
│  └───────────┘ └───────────┘ └───────────┘ └───────────────┘ │
└──────────────────────────────────────────────────────────────┘
                                │
┌───────────────────────────────▼──────────────────────────────┐
│                         DATA LAYER                            │
│  ┌───────────────┐  ┌───────────────┐  ┌───────────────────┐ │
│  │  PostgreSQL   │  │    Qdrant     │  │       S3          │ │
│  │  (metadata)   │  │  (vectors)    │  │   (files)         │ │
│  └───────────────┘  └───────────────┘  └───────────────────┘ │
└──────────────────────────────────────────────────────────────┘
```

### Database Schema (Core Tables)

```sql
-- Users (managed by Clerk, we store metadata)
CREATE TABLE users (
    id UUID PRIMARY KEY,
    clerk_id VARCHAR UNIQUE NOT NULL,
    email VARCHAR NOT NULL,
    name VARCHAR,
    plan VARCHAR DEFAULT 'free',
    language VARCHAR DEFAULT 'en',
    created_at TIMESTAMP DEFAULT NOW()
);

-- Workspaces
CREATE TABLE workspaces (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    name VARCHAR NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Folders
CREATE TABLE folders (
    id UUID PRIMARY KEY,
    workspace_id UUID REFERENCES workspaces(id),
    name VARCHAR NOT NULL,
    parent_id UUID REFERENCES folders(id),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Files
CREATE TABLE files (
    id UUID PRIMARY KEY,
    folder_id UUID REFERENCES folders(id),
    name VARCHAR NOT NULL,
    s3_key VARCHAR NOT NULL,
    file_type VARCHAR,
    size_bytes BIGINT,
    vector_status VARCHAR DEFAULT 'pending', -- pending, processing, ready, error
    created_at TIMESTAMP DEFAULT NOW()
);

-- Agents
CREATE TABLE agents (
    id UUID PRIMARY KEY,
    workspace_id UUID REFERENCES workspaces(id),
    name VARCHAR NOT NULL,
    avatar VARCHAR,
    system_prompt TEXT,
    language VARCHAR DEFAULT 'en',
    is_public BOOLEAN DEFAULT FALSE,
    template_id VARCHAR, -- if created from pre-built
    created_at TIMESTAMP DEFAULT NOW()
);

-- Agent Folder Access
CREATE TABLE agent_folders (
    agent_id UUID REFERENCES agents(id),
    folder_id UUID REFERENCES folders(id),
    PRIMARY KEY (agent_id, folder_id)
);

-- Agent Tools
CREATE TABLE agent_tools (
    agent_id UUID REFERENCES agents(id),
    tool_name VARCHAR NOT NULL,
    enabled BOOLEAN DEFAULT TRUE,
    config JSONB,
    PRIMARY KEY (agent_id, tool_name)
);

-- Integrations (user's connected services)
CREATE TABLE integrations (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    type VARCHAR NOT NULL, -- google_calendar, postgresql, custom_api, etc.
    name VARCHAR NOT NULL,
    config JSONB, -- encrypted connection details
    status VARCHAR DEFAULT 'active',
    created_at TIMESTAMP DEFAULT NOW()
);

-- Agent Integrations
CREATE TABLE agent_integrations (
    agent_id UUID REFERENCES agents(id),
    integration_id UUID REFERENCES integrations(id),
    permissions JSONB, -- what agent can do with this integration
    PRIMARY KEY (agent_id, integration_id)
);

-- Chat Sessions
CREATE TABLE chat_sessions (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    agent_id UUID REFERENCES agents(id), -- NULL for general chat
    title VARCHAR,
    created_at TIMESTAMP DEFAULT NOW(),
    last_message_at TIMESTAMP
);

-- Chat Messages
CREATE TABLE chat_messages (
    id UUID PRIMARY KEY,
    session_id UUID REFERENCES chat_sessions(id),
    role VARCHAR NOT NULL, -- user, assistant, tool
    content TEXT NOT NULL,
    tool_calls JSONB,
    sources JSONB, -- RAG citations
    created_at TIMESTAMP DEFAULT NOW()
);

-- Usage tracking
CREATE TABLE usage (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    date DATE NOT NULL,
    input_tokens BIGINT DEFAULT 0,
    output_tokens BIGINT DEFAULT 0,
    files_uploaded INT DEFAULT 0,
    messages_sent INT DEFAULT 0
);
```

### API Endpoints

```
Authentication (Clerk handles):
POST   /api/auth/webhook          # Clerk webhook for user sync

Workspaces:
GET    /api/workspaces            # List user's workspaces
POST   /api/workspaces            # Create workspace
GET    /api/workspaces/:id        # Get workspace details
DELETE /api/workspaces/:id        # Delete workspace

Folders:
GET    /api/workspaces/:id/folders      # List folders
POST   /api/workspaces/:id/folders      # Create folder
PATCH  /api/folders/:id                  # Update folder
DELETE /api/folders/:id                  # Delete folder

Files:
GET    /api/folders/:id/files     # List files in folder
POST   /api/folders/:id/files     # Upload file(s)
GET    /api/files/:id             # Get file details
DELETE /api/files/:id             # Delete file
GET    /api/files/:id/download    # Download file

Agents:
GET    /api/agents                # List user's agents
GET    /api/agents/templates      # List pre-built templates
POST   /api/agents                # Create agent
GET    /api/agents/:id            # Get agent details
PATCH  /api/agents/:id            # Update agent
DELETE /api/agents/:id            # Delete agent
POST   /api/agents/:id/clone      # Clone agent

Integrations:
GET    /api/integrations          # List user's integrations
POST   /api/integrations          # Add integration
GET    /api/integrations/:id      # Get integration details
DELETE /api/integrations/:id      # Remove integration
POST   /api/integrations/:id/test # Test connection

Chat:
GET    /api/chat/sessions         # List chat sessions
POST   /api/chat/sessions         # Create session
GET    /api/chat/sessions/:id     # Get session with messages
DELETE /api/chat/sessions/:id     # Delete session
POST   /api/chat/sessions/:id/messages  # Send message (streaming response)

General:
POST   /api/chat/general          # General chat (no agent)
```

---

## Pricing

### Plans

| Feature | Free | Starter (₹499/mo) | Pro (₹1499/mo) | Team (₹3999/mo) |
|---------|------|-------------------|----------------|-----------------|
| Messages/day | 20 | 200 | Unlimited | Unlimited |
| Agents | 1 | 5 | 20 | 50 |
| File storage | 100MB | 2GB | 10GB | 50GB |
| Pre-built agents | 3 | All | All | All |
| Custom agents | ❌ | ✅ | ✅ | ✅ |
| Integrations | ❌ | 2 | 10 | Unlimited |
| Database/SSH | ❌ | ❌ | ✅ | ✅ |
| API access | ❌ | ❌ | ✅ | ✅ |
| Team members | 1 | 1 | 1 | 10 |
| Support | Community | Email | Priority | Dedicated |

### Unit Economics (Estimated)

**Cost per user/month:**
- Light user (Free): ~₹30-50 (loss leader)
- Starter: ~₹80-120
- Pro: ~₹200-400

**Target margins:**
- Starter: 70-80%
- Pro: 70-75%
- Team: 75-80%

---

## Security

### Credential Management
- All credentials encrypted at rest (AWS Secrets Manager)
- Credentials never logged
- User can revoke any integration instantly
- Short-lived access tokens where possible

### Data Isolation
- Per-user vector namespaces in Qdrant
- Row-level security in PostgreSQL
- S3 bucket policies per user

### SSH Access (Phase 3)
- Requires explicit user approval per command
- Command allowlist/blocklist
- Audit log of all commands
- Time-limited sessions

---

## Roadmap

### Phase 1: MVP (Weeks 1-6)
**Goal:** Working product with core features

- [ ] Auth (Clerk) + user onboarding
- [ ] Workspace + folder + file management
- [ ] File upload → S3 + Qdrant vectorization
- [ ] General chat with Bedrock
- [ ] Basic RAG (search user's files)
- [ ] 3 pre-built agents (PDF, Hindi, CSV)
- [ ] Hindi/English language toggle
- [ ] Landing page + basic pricing page
- [ ] Stripe integration (free + Starter)

### Phase 2: Custom Agents (Weeks 7-10)
**Goal:** User-created agents with integrations

- [ ] Agent builder UI
- [ ] Custom system prompts
- [ ] Folder access permissions
- [ ] Google Calendar integration (OAuth)
- [ ] Google Drive integration (OAuth)
- [ ] Custom API integration
- [ ] Tool enable/disable per agent
- [ ] Agent sharing (public link)
- [ ] More pre-built agents

### Phase 3: Power Features (Weeks 11-14)
**Goal:** Advanced integrations, team features

- [ ] PostgreSQL/MySQL read-only access
- [ ] SSH execution (with approval flow)
- [ ] Notion integration
- [ ] Google Sheets integration
- [ ] Team workspaces
- [ ] Agent marketplace (browse public agents)
- [ ] API access for developers
- [ ] Advanced analytics

### Phase 4: Scale (Weeks 15+)
**Goal:** Growth and optimization

- [ ] Mobile app (React Native)
- [ ] WhatsApp integration
- [ ] Voice input/output
- [ ] More regional languages
- [ ] Enterprise features (SSO, audit logs)
- [ ] Agent templates marketplace

---

## Success Metrics

### North Star
**Weekly Active Agents Created** — users building their own agents

### Phase 1 Targets (Week 6)
- 500 signups
- 100 WAU
- 50 paid users
- 200 agents created

### Phase 2 Targets (Week 10)
- 2,000 signups
- 500 WAU
- 200 paid users
- 1,000 agents created
- 500 integrations connected

---

## Open Questions

1. **Domain:** Is agentforge.com available?
2. **Regional languages:** Start with Hindi only or add more?
3. **SSH access:** Include in MVP or defer?
4. **Mobile:** PWA or native app?
5. **WhatsApp:** Priority integration?

---

## Appendix

### Competitor Analysis

| Competitor | Strengths | Weaknesses | Our Angle |
|------------|-----------|------------|-----------|
| ChatGPT | Brand, capability | No integrations, no memory | Integrations + persistence |
| CustomGPT | Easy chatbots | Website focus only | Broader use case |
| Lindy.ai | Good agents | US-focused, expensive | India-first, affordable |
| Relevance.ai | Powerful tools | Developer-focused | Simpler UX |
| Notion AI | In-context | Locked to Notion | Works with anything |

### Tech References

- MSME ODR Bedrock implementation: `~/indiaai-challenges/src/common/bedrock_client.py`
- Tool calling pattern: `~/indiaai-challenges/src/msme_odr/tools/bedrock_tools.py`
- Chat service: `~/indiaai-challenges/src/msme_odr/services/chat_service.py`

---

**Document Status:** Draft v1.0
**Next Steps:** Review, finalize MVP scope, begin development
