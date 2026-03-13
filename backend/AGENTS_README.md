# AgentForge - Agent System Documentation

## Overview

The AgentForge agent system provides a flexible, extensible framework for creating custom AI agents with specialized capabilities. This document covers the complete implementation including schemas, API routes, services, tools, and pre-built agent templates.

## Architecture

```
backend/
├── app/
│   ├── schemas/
│   │   └── agent.py              # Pydantic schemas for agents
│   ├── api/v1/
│   │   └── agents.py             # API routes for agent CRUD
│   ├── services/
│   │   └── agent_service.py      # Business logic for agents
│   ├── tools/
│   │   ├── registry.py           # Central tool registry
│   │   └── core/
│   │       ├── pdf_extract.py    # PDF extraction tool
│   │       ├── summarize.py      # Text summarization tool
│   │       ├── csv_parse.py      # CSV parsing tool
│   │       └── web_search.py     # Web search tool
│   └── data/
│       └── agent_templates.py    # Pre-built agent definitions
└── scripts/
    └── seed_templates.py         # Template seed script
```

## Components

### 1. Schemas (`app/schemas/agent.py`)

Pydantic models for agent data validation and serialization:

- **`AgentCreate`** - Create new agent
- **`AgentUpdate`** - Update existing agent
- **`AgentResponse`** - Agent data response
- **`AgentTemplateResponse`** - Pre-built template response
- **`ToolConfig`** - Tool configuration for agents
- **`ToolDefinition`** - Tool metadata and parameters

### 2. API Routes (`app/api/v1/agents.py`)

RESTful endpoints for agent management:

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/agents` | List user's agents |
| GET | `/agents/templates` | List pre-built templates |
| POST | `/agents` | Create agent (or from template) |
| POST | `/agents/from-template/{id}` | Create from template |
| GET | `/agents/{id}` | Get agent details |
| PATCH | `/agents/{id}` | Update agent |
| DELETE | `/agents/{id}` | Delete agent |
| POST | `/agents/{id}/clone` | Clone agent |

### 3. Service Layer (`app/services/agent_service.py`)

Business logic for agent operations:

- **`list_agents()`** - Get user's agents with optional workspace filter
- **`get_agent()`** - Get single agent with ownership check
- **`create_agent()`** - Create agent with full configuration
- **`create_from_template()`** - Create agent from pre-built template
- **`update_agent()`** - Update agent configuration
- **`delete_agent()`** - Delete agent and associations
- **`clone_agent()`** - Duplicate existing agent
- **`get_templates()`** - List available templates

### 4. Tool System (`app/tools/`)

Extensible tool registry and core tools:

#### Tool Registry (`registry.py`)

Central registry for tool registration and execution:

```python
from app.tools.registry import tool_registry, register_tool, ToolParameter

# Register a tool
@register_tool(
    name="my_tool",
    description="Tool description",
    parameters=[
        ToolParameter(
            name="param1",
            type="string",
            description="Parameter description",
            required=True
        )
    ],
    category="core"
)
async def my_tool_handler(arguments, context):
    # Tool implementation
    return {"result": "data"}
```

#### Core Tools

**1. PDF Extract (`pdf_extract.py`)**
- Extract text from PDF files
- Support for page ranges
- Parameters: `file_id`, `pages`

**2. Summarize (`summarize.py`)**
- Generate text summaries using LLM
- Support for brief/medium/detailed lengths
- Parameters: `text`, `length`, `focus`

**3. CSV Parse (`csv_parse.py`)**
- Parse CSV files with statistics
- Actions: preview, full, stats, columns
- Parameters: `file_id`, `action`, `columns`, `limit`

**4. Web Search (`web_search.py`)**
- Search the web using Brave API
- Returns titles, URLs, snippets
- Parameters: `query`, `count`, `country`

### 5. Pre-built Agent Templates (`app/data/agent_templates.py`)

Six production-ready agent templates:

#### 📄 PDF Analyzer
- **Purpose**: Extract, analyze, and answer questions about PDFs
- **Tools**: pdf_extract, summarize
- **Use Cases**: Summarize reports, extract invoice data, document Q&A

#### 🗣️ Hindi Assistant
- **Purpose**: Bilingual assistant for Hindi-speaking users
- **Tools**: summarize, web_search
- **Language**: Hindi (Devanagari)
- **Use Cases**: Chat in Hindi, translate, explain concepts

#### 📊 Data Analyst
- **Purpose**: Analyze CSV/Excel data without coding
- **Tools**: csv_parse, summarize
- **Use Cases**: Sales analysis, data insights, statistics

#### 📝 Doc Creator
- **Purpose**: Generate professional documents and reports
- **Tools**: summarize, pdf_extract
- **Use Cases**: Business reports, meeting notes, proposals

#### 🔍 Web Researcher
- **Purpose**: Search and synthesize web information
- **Tools**: web_search, summarize
- **Use Cases**: Research topics, verify facts, current events

#### 💰 Invoice Reader
- **Purpose**: Extract data from invoices and receipts
- **Tools**: pdf_extract, csv_parse
- **Use Cases**: Expense tracking, bookkeeping, data extraction

## Usage Examples

### Creating an Agent from Template

```python
from app.services.agent_service import AgentService

service = AgentService(db)

# Create PDF Analyzer agent
agent = service.create_from_template(
    user_id=user_id,
    workspace_id=workspace_id,
    template_id="pdf_analyzer",
    name="My PDF Assistant"  # Optional custom name
)
```

### Creating a Custom Agent

```python
from app.schemas.agent import AgentCreate, ToolConfig

agent_data = AgentCreate(
    workspace_id=workspace_id,
    name="Custom Agent",
    avatar="🤖",
    system_prompt="You are a helpful assistant...",
    language="en",
    folder_ids=[folder1_id, folder2_id],
    tools=[
        ToolConfig(tool_name="pdf_extract", enabled=True),
        ToolConfig(tool_name="summarize", enabled=True)
    ],
    integration_ids=[]
)

agent = service.create_agent(user_id, agent_data)
```

### Using Tools in Chat

Tools are automatically available to agents that have them enabled. The chat service will:

1. Detect when the LLM wants to use a tool
2. Execute the tool with provided arguments
3. Return results to the LLM
4. Continue the conversation

Example tool call flow:
```
User: "Summarize the PDF in my Documents folder"
  ↓
LLM: "I'll use pdf_extract to read it"
  ↓
Tool: pdf_extract(file_id="123", pages="all")
  ↓
LLM: "Here's a summary: ..."
```

## API Examples

### List Agents

```bash
GET /api/agents?workspace_id=550e8400-e29b-41d4-a716-446655440000
Authorization: Bearer <token>

Response:
[
  {
    "id": "990e8400-e29b-41d4-a716-446655440000",
    "workspace_id": "660e8400-e29b-41d4-a716-446655440000",
    "name": "PDF Analyzer",
    "avatar": "📄",
    "system_prompt": "You are PDF Analyzer...",
    "language": "en",
    "is_public": false,
    "template_id": "pdf_analyzer",
    "folder_ids": ["770e8400-e29b-41d4-a716-446655440000"],
    "tools": [
      {"tool_name": "pdf_extract", "enabled": true}
    ],
    "integration_ids": [],
    "created_at": "2026-02-12T10:00:00Z",
    "updated_at": "2026-02-12T10:00:00Z"
  }
]
```

### Create Agent from Template

```bash
POST /api/agents
Authorization: Bearer <token>
Content-Type: application/json

{
  "workspace_id": "660e8400-e29b-41d4-a716-446655440000",
  "template_id": "pdf_analyzer",
  "name": "My Document Assistant"
}

Response: 201 Created
{
  "id": "...",
  "name": "My Document Assistant",
  ...
}
```

### Update Agent

```bash
PATCH /api/agents/990e8400-e29b-41d4-a716-446655440000
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Updated Name",
  "folder_ids": ["new-folder-id"],
  "tools": [
    {"tool_name": "pdf_extract", "enabled": true},
    {"tool_name": "web_search", "enabled": true}
  ]
}

Response: 200 OK
```

## Database Schema

### Agents Table

```sql
CREATE TABLE agents (
    id UUID PRIMARY KEY,
    workspace_id UUID REFERENCES workspaces(id),
    name VARCHAR(100) NOT NULL,
    avatar VARCHAR(10),
    system_prompt TEXT,
    language VARCHAR(10) DEFAULT 'en',
    is_public BOOLEAN DEFAULT false,
    template_id VARCHAR(50),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

### Agent Folders (Junction Table)

```sql
CREATE TABLE agent_folders (
    agent_id UUID REFERENCES agents(id),
    folder_id UUID REFERENCES folders(id),
    PRIMARY KEY (agent_id, folder_id)
);
```

### Agent Tools (Junction Table)

```sql
CREATE TABLE agent_tools (
    agent_id UUID REFERENCES agents(id),
    tool_name VARCHAR(50),
    enabled BOOLEAN DEFAULT true,
    config TEXT,  -- JSON config
    PRIMARY KEY (agent_id, tool_name)
);
```

### Agent Integrations (Junction Table)

```sql
CREATE TABLE agent_integrations (
    agent_id UUID REFERENCES agents(id),
    integration_id UUID REFERENCES integrations(id),
    permissions TEXT,  -- JSON permissions
    PRIMARY KEY (agent_id, integration_id)
);
```

## Deployment

### Initialize Templates

Templates are loaded from code on startup. Run the seed script to verify:

```bash
python scripts/seed_templates.py
```

This will display all available templates but doesn't modify the database (templates are code-based, not DB-based).

### Environment Variables

```bash
# Required for tools
AWS_REGION=us-east-1
BRAVE_API_KEY=your_brave_api_key  # For web_search tool

# Database
DATABASE_URL=postgresql://user:pass@host:5432/agentforge

# S3 for file storage (used by pdf_extract, csv_parse)
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
S3_BUCKET=agentforge-files
```

### Testing

Test agent creation:

```python
import pytest
from app.services.agent_service import AgentService

def test_create_agent_from_template(db_session, user):
    service = AgentService(db_session)
    
    agent = service.create_from_template(
        user_id=user.id,
        workspace_id=workspace.id,
        template_id="pdf_analyzer"
    )
    
    assert agent.name == "PDF Analyzer"
    assert agent.template_id == "pdf_analyzer"
    assert len(agent.tools) == 2
```

## Adding New Tools

To add a new tool:

1. Create tool file in `app/tools/core/` or `app/tools/integration/`
2. Use `@register_tool` decorator
3. Implement async handler function
4. Import in `app/tools/__init__.py`

Example:

```python
# app/tools/core/my_new_tool.py

from app.tools.registry import register_tool, ToolParameter

@register_tool(
    name="my_new_tool",
    description="Does something useful",
    parameters=[
        ToolParameter(
            name="input_text",
            type="string",
            description="Text to process",
            required=True
        )
    ],
    category="core"
)
async def my_new_tool_handler(arguments, context):
    input_text = arguments["input_text"]
    # Tool logic here
    return {"output": "processed text"}
```

## Adding New Agent Templates

To add a new pre-built agent:

1. Define template in `app/data/agent_templates.py`
2. Add to `ALL_TEMPLATES` list
3. Include system prompt, tools, and metadata
4. Restart server (templates are loaded on startup)

Example:

```python
NEW_AGENT = AgentTemplate(
    template_id="my_agent",
    name="My Agent",
    avatar="🎯",
    description="Brief description",
    category="productivity",
    system_prompt="You are...",
    default_tools=["tool1", "tool2"],
    default_language="en",
    use_cases=["Use case 1", "Use case 2"]
)

ALL_TEMPLATES = [
    # ... existing templates
    NEW_AGENT
]
```

## Security Considerations

1. **Tool Execution**: Tools run with user context - always validate ownership
2. **File Access**: Tools can only access files in user's workspace
3. **Integration Permissions**: Check integration ownership before use
4. **Rate Limiting**: Enforce per-user tool execution limits
5. **System Prompts**: Validate and sanitize user-provided prompts

## Performance

- Tool execution timeout: 30 seconds
- Max concurrent tools: 5 per agent
- Template loading: Cached on startup
- Database queries: Optimized with eager loading

## Troubleshooting

### Agent creation fails
- Check workspace ownership
- Verify folder IDs exist
- Ensure tools are registered

### Tools not working
- Check context (db, s3_client) is passed
- Verify file permissions
- Check API keys for external tools

### Templates not showing
- Restart server after template changes
- Check `ALL_TEMPLATES` list
- Verify import in `__init__.py`

## Next Steps

- [ ] Add more core tools (translate, chart_gen, calculate)
- [ ] Implement integration tools (gcal, database, API)
- [ ] Add tool approval system for sensitive actions
- [ ] Create agent analytics and usage tracking
- [ ] Build agent marketplace for sharing

## Support

For issues or questions:
- Check logs in CloudWatch
- Review error responses for details
- Contact backend team

---

**Last Updated**: February 12, 2026  
**Version**: 1.0  
**Status**: ✅ Production Ready
