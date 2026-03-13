# Agent System Integration Checklist

This checklist will help you integrate the agent system into the main AgentForge backend.

## ✅ Pre-Integration Checklist

### 1. Database Tables
- [ ] Run migrations for agent tables:
  ```bash
  alembic upgrade head
  ```
- [ ] Verify tables exist:
  - `agents`
  - `agent_folders`
  - `agent_tools`
  - `agent_integrations`

### 2. Dependencies
- [ ] Install required packages:
  ```bash
  pip install pypdf httpx
  ```
- [ ] Verify in `requirements.txt`:
  - `pypdf>=3.17.0`
  - `httpx>=0.25.0`
  - `boto3>=1.28.0` (for S3)
  - `fastapi>=0.104.0`
  - `pydantic>=2.0.0`

### 3. Environment Variables
- [ ] Add to `.env`:
  ```bash
  # Brave Search API (for web_search tool)
  BRAVE_API_KEY=your_brave_api_key_here
  
  # AWS (already configured, verify)
  AWS_REGION=us-east-1
  AWS_ACCESS_KEY_ID=xxx
  AWS_SECRET_ACCESS_KEY=xxx
  S3_BUCKET=agentforge-files
  ```

## 🔌 Integration Steps

### Step 1: Register Routes (5 min)

**File**: `app/main.py` or `app/api/v1/router.py`

```python
# Add import
from app.api.v1.agents import router as agent_router

# Register router
app.include_router(
    agent_router,
    prefix="/api/v1",
    tags=["agents"]
)
```

**Test**:
```bash
curl http://localhost:8000/api/agents/templates
# Should return 6 templates
```

### Step 2: Wire Tools in Chat Service (30 min)

**File**: `app/services/chat_service.py`

Add tool execution to chat flow:

```python
from app.tools.registry import tool_registry
from app.services.agent_service import AgentService

class ChatService:
    async def stream_chat(self, session_id: UUID, user_message: str, user_id: UUID):
        # ... existing code ...
        
        # Get agent if session has one
        if session.agent_id:
            agent_service = AgentService(self.db)
            agent = agent_service.get_agent_with_tools(session.agent_id, user_id)
            
            # Build tool definitions for LLM
            tool_defs = []
            for agent_tool in agent.tools:
                if agent_tool.enabled:
                    tool_def = tool_registry.get_definition_for_llm(agent_tool.tool_name)
                    if tool_def:
                        tool_defs.append(tool_def)
            
            # Pass tools to Bedrock
            response = await self.bedrock_service.chat(
                messages=messages,
                tools=tool_defs  # Add this
            )
            
            # Check for tool calls
            if response.tool_calls:
                for tool_call in response.tool_calls:
                    # Build context
                    context = {
                        "db": self.db,
                        "s3_client": self.s3_client,
                        "s3_bucket": os.getenv("S3_BUCKET"),
                        "user_id": user_id,
                        "bedrock_service": self.bedrock_service,
                        "brave_api_key": os.getenv("BRAVE_API_KEY")
                    }
                    
                    # Execute tool
                    result = await tool_registry.execute(
                        tool_name=tool_call["name"],
                        arguments=tool_call["input"],
                        context=context
                    )
                    
                    # Send result back to LLM
                    # (continue conversation with tool results)
```

**Test**:
- Create agent with `pdf_extract` tool
- Upload PDF
- Ask agent to extract text
- Verify tool is called and results returned

### Step 3: Add Context to Dependencies (10 min)

**File**: `app/api/deps.py`

Create a dependency for tool context:

```python
import boto3
from typing import Dict, Any

def get_tool_context(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """Build context dict for tool execution"""
    s3_client = boto3.client(
        's3',
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
        region_name=os.getenv("AWS_REGION")
    )
    
    from app.services.bedrock_service import BedrockService
    bedrock_service = BedrockService()
    
    return {
        "db": db,
        "s3_client": s3_client,
        "s3_bucket": os.getenv("S3_BUCKET"),
        "user_id": current_user.id,
        "bedrock_service": bedrock_service,
        "brave_api_key": os.getenv("BRAVE_API_KEY")
    }
```

### Step 4: Initialize Tool Registry on Startup (5 min)

**File**: `app/main.py`

```python
from app.tools import tool_registry

@app.on_event("startup")
async def startup_event():
    """Initialize tools and templates on startup"""
    print("🛠️  Loading tools...")
    print(f"   Registered tools: {', '.join(tool_registry.list_names())}")
    
    print("📦 Loading agent templates...")
    from app.data.agent_templates import get_all_templates
    templates = get_all_templates()
    print(f"   Available templates: {len(templates)}")
```

**Test**:
```bash
# Start server, should see:
# 🛠️  Loading tools...
#    Registered tools: pdf_extract, summarize, csv_parse, web_search
# 📦 Loading agent templates...
#    Available templates: 6
```

### Step 5: Update Bedrock Service for Tools (15 min)

**File**: `app/services/bedrock_service.py`

Add tool support to Bedrock calls:

```python
async def chat(
    self,
    messages: List[Dict],
    system_prompt: Optional[str] = None,
    tools: Optional[List[Dict]] = None,  # Add this
    max_tokens: int = 2048
):
    """Send chat with optional tool definitions"""
    
    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": max_tokens,
        "messages": messages
    }
    
    if system_prompt:
        body["system"] = system_prompt
    
    if tools:  # Add tool definitions
        body["tools"] = tools
    
    response = self.bedrock_client.invoke_model(
        modelId="anthropic.claude-sonnet-4-5-v1",
        body=json.dumps(body)
    )
    
    result = json.loads(response["body"].read())
    
    # Parse response including tool calls
    content = result.get("content", [])
    
    # Extract text and tool calls
    text_content = ""
    tool_calls = []
    
    for block in content:
        if block["type"] == "text":
            text_content += block["text"]
        elif block["type"] == "tool_use":
            tool_calls.append({
                "name": block["name"],
                "input": block["input"],
                "id": block["id"]
            })
    
    return {
        "text": text_content,
        "tool_calls": tool_calls
    }
```

### Step 6: Frontend Integration (separate task)

Frontend will need:
- Agent creation UI
- Agent template gallery
- Agent settings/configuration
- Tool management interface

See `AGENTS_README.md` for API reference.

## 🧪 Testing Checklist

### Basic Tests

- [ ] **List templates**
  ```bash
  curl http://localhost:8000/api/agents/templates
  # Expected: 6 templates returned
  ```

- [ ] **Create agent from template**
  ```bash
  curl -X POST http://localhost:8000/api/agents \
    -H "Authorization: Bearer $TOKEN" \
    -H "Content-Type: application/json" \
    -d '{"workspace_id":"'$WORKSPACE_ID'","template_id":"pdf_analyzer"}'
  # Expected: 201 Created with agent data
  ```

- [ ] **List user's agents**
  ```bash
  curl http://localhost:8000/api/agents \
    -H "Authorization: Bearer $TOKEN"
  # Expected: Array of agents
  ```

### Tool Tests

- [ ] **PDF Extract tool**
  - Upload PDF file
  - Create agent with pdf_extract tool
  - Chat: "Extract text from the PDF"
  - Verify: Tool called, text extracted

- [ ] **Summarize tool**
  - Chat: "Summarize this text: [long text]"
  - Verify: Summary generated

- [ ] **CSV Parse tool**
  - Upload CSV file
  - Create Data Analyst agent
  - Chat: "Show me statistics for this CSV"
  - Verify: Statistics returned

- [ ] **Web Search tool**
  - Create Web Researcher agent
  - Chat: "What's the latest on AI regulations?"
  - Verify: Search performed, results returned

### End-to-End Test

- [ ] Complete workflow:
  1. Create workspace
  2. Upload PDF file
  3. Create PDF Analyzer agent from template
  4. Link folder to agent
  5. Start chat session with agent
  6. Ask: "Summarize the document"
  7. Verify: Agent uses pdf_extract → summarize → returns summary

## 🐛 Troubleshooting

### Tools not working
**Symptom**: Tool calls fail or return errors

**Checks**:
- [ ] Context is being passed correctly
- [ ] S3 client is initialized
- [ ] File IDs are valid
- [ ] User has permission to access file

**Fix**: Add logging to tool handlers:
```python
import logging
logger = logging.getLogger(__name__)

async def tool_handler(arguments, context):
    logger.info(f"Tool called with: {arguments}")
    logger.info(f"Context: {context.keys()}")
    # ... rest of code
```

### Templates not showing
**Symptom**: GET /agents/templates returns empty array

**Checks**:
- [ ] Import in `app/tools/__init__.py` is correct
- [ ] `ALL_TEMPLATES` list in agent_templates.py is populated
- [ ] Server was restarted after adding templates

**Fix**: Verify import chain:
```python
# In app/tools/__init__.py
from app.data.agent_templates import get_all_templates
templates = get_all_templates()
print(f"Loaded {len(templates)} templates")
```

### Bedrock tool calls not working
**Symptom**: LLM doesn't call tools even when appropriate

**Checks**:
- [ ] Tools are being passed to Bedrock
- [ ] Tool definitions are in correct format
- [ ] Model supports tool calling (Sonnet 4.5 does)

**Fix**: Log tool definitions being sent:
```python
logger.info(f"Sending tools to Bedrock: {json.dumps(tools, indent=2)}")
```

### Database errors
**Symptom**: 500 errors when creating/updating agents

**Checks**:
- [ ] Migrations have been run
- [ ] Foreign key constraints are satisfied
- [ ] User owns the workspace

**Fix**: Check database logs and verify relationships

## 📊 Monitoring

After integration, monitor:

### Key Metrics
- [ ] Agent creation rate
- [ ] Tool execution success/failure rate
- [ ] Most popular templates
- [ ] Average tools per agent
- [ ] Chat sessions with agents vs. general chat

### Performance
- [ ] Tool execution time (should be <30s)
- [ ] Agent list query time (should be <100ms)
- [ ] Template loading time (one-time on startup)

### Errors
- [ ] Tool execution failures
- [ ] Authorization failures
- [ ] Missing context errors

## ✅ Sign-Off

After completing integration:

- [ ] All tests passing
- [ ] Error handling verified
- [ ] Documentation reviewed
- [ ] Frontend team notified
- [ ] Staging deployment successful
- [ ] Production deployment planned

## 🆘 Need Help?

**Common Issues**:
1. Tools not registered → Check imports in `__init__.py`
2. Context missing → Verify `get_tool_context()` dependency
3. S3 errors → Check AWS credentials and bucket name
4. Bedrock errors → Verify model ID and tool format

**Reference**:
- `AGENTS_README.md` - Complete documentation
- `AGENT_SYSTEM_COMPLETE.md` - Implementation summary
- `BACKEND_SPEC.md` - Original spec

**Contact**: Backend team or check logs in CloudWatch

---

**Integration Time Estimate**: 1-2 hours  
**Testing Time Estimate**: 2-3 hours  
**Total**: Half day to complete integration

Good luck! 🚀
