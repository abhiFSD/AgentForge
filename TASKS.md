# AgentForge - Complete Task Breakdown

**Version:** 1.0  
**Date:** February 12, 2026  
**Total Tasks:** 130  
**Total Estimated Hours:** 730-870 hours

---

## Summary Table

| Phase | Total Tasks | Total Hours | Weeks | Focus |
|-------|-------------|-------------|-------|-------|
| Phase 1: MVP | 60 | 330-400 | 1-6 | Core platform, basic RAG, 3 pre-built agents |
| Phase 2: Custom Agents | 35 | 200-240 | 7-10 | Agent builder, OAuth integrations, sharing |
| Phase 3: Power Features | 35 | 200-230 | 11-14 | Database/SSH, teams, marketplace, API |
| **Total** | **130** | **730-870** | **14** | **Full platform** |

---

## Phase 1: MVP (Weeks 1-6)

### Infrastructure Setup

### TASK-001: AWS Account & IAM Setup
**Phase:** 1  
**Type:** Infra  
**Priority:** P0 (critical)  
**Estimate:** 2 hours  
**Dependencies:** None  
**Description:**
Set up AWS account, create IAM users/roles for development and production environments.

**Acceptance Criteria:**
- [ ] AWS account created and billing configured
- [ ] IAM user for CI/CD with limited permissions
- [ ] IAM roles for ECS tasks (backend)
- [ ] IAM roles for S3 access
- [ ] Secrets Manager access configured

**Technical Notes:**
- Use principle of least privilege
- Document all IAM policies in `docs/aws-iam.md`

---

### TASK-002: AWS Bedrock Access Setup
**Phase:** 1  
**Type:** Infra  
**Priority:** P0 (critical)  
**Estimate:** 2 hours  
**Dependencies:** TASK-001  
**Description:**
Request and enable AWS Bedrock access, configure Claude Sonnet 4.5 model access.

**Acceptance Criteria:**
- [ ] Bedrock access enabled in AWS account
- [ ] Claude Sonnet 4.5 model access granted
- [ ] Test API call successful
- [ ] Region selected (us-east-1 recommended)

**Technical Notes:**
- May require AWS support ticket for Bedrock access
- Document model IDs and pricing in `docs/bedrock.md`

---

### TASK-003: S3 Buckets Setup
**Phase:** 1  
**Type:** Infra  
**Priority:** P0 (critical)  
**Estimate:** 2 hours  
**Dependencies:** TASK-001  
**Description:**
Create S3 buckets for file storage with proper lifecycle policies and encryption.

**Acceptance Criteria:**
- [ ] Production bucket created: `agentforge-files-prod`
- [ ] Development bucket created: `agentforge-files-dev`
- [ ] Encryption enabled (AES-256)
- [ ] Lifecycle policy: delete incomplete multipart uploads after 7 days
- [ ] CORS configured for frontend uploads
- [ ] Public access blocked

**Technical Notes:**
- Use server-side encryption
- Bucket naming: `agentforge-files-{env}`
- Set up pre-signed URL generation for uploads

---

### TASK-004: PostgreSQL Database Setup
**Phase:** 1  
**Type:** Infra  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-001  
**Description:**
Set up PostgreSQL database using Supabase or AWS RDS with proper configuration.

**Acceptance Criteria:**
- [ ] Database instance created
- [ ] Connection strings stored in AWS Secrets Manager
- [ ] Database backups configured (daily)
- [ ] SSL/TLS enabled
- [ ] Performance insights enabled
- [ ] Connection pooling configured

**Technical Notes:**
- Recommended: Supabase for faster setup + built-in features
- Alternative: AWS RDS PostgreSQL 15+
- Document schema migrations approach (Alembic)

---

### TASK-005: Qdrant Cloud Setup
**Phase:** 1  
**Type:** Infra  
**Priority:** P0 (critical)  
**Estimate:** 2 hours  
**Dependencies:** None  
**Description:**
Set up Qdrant Cloud account and create vector collection for document embeddings.

**Acceptance Criteria:**
- [ ] Qdrant Cloud account created
- [ ] Collection created with proper schema
- [ ] API key generated and stored in Secrets Manager
- [ ] Test embedding insertion/retrieval successful
- [ ] Namespace strategy documented

**Technical Notes:**
- Collection name: `agentforge_docs`
- Vector size: 1536 (if using AWS Titan embeddings) or 1024 (if using Cohere)
- Distance metric: Cosine
- Use namespaces per user: `user_{user_id}`

---

### TASK-006: Vercel Project Setup
**Phase:** 1  
**Type:** Infra  
**Priority:** P0 (critical)  
**Estimate:** 2 hours  
**Dependencies:** None  
**Description:**
Create Vercel project for Next.js frontend with environment variables and domain setup.

**Acceptance Criteria:**
- [ ] Vercel project created and linked to GitHub repo
- [ ] Production domain configured: agentforge.com
- [ ] Preview deployments enabled
- [ ] Environment variables configured
- [ ] Build settings optimized

**Technical Notes:**
- Use Next.js 15 with App Router
- Enable automatic preview deployments for PRs
- Set `NEXT_PUBLIC_` prefix for client-side env vars

---

### TASK-007: AWS ECS Setup for Backend
**Phase:** 1  
**Type:** Infra  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-001  
**Description:**
Set up AWS ECS cluster for FastAPI backend with load balancer and auto-scaling.

**Acceptance Criteria:**
- [ ] ECS cluster created
- [ ] Task definition created for FastAPI app
- [ ] Application Load Balancer configured
- [ ] Auto-scaling policy configured
- [ ] Health checks configured
- [ ] CloudWatch logs enabled

**Technical Notes:**
- Use Fargate for serverless containers
- Minimum 1 task, maximum 10 tasks
- Health check path: `/health`
- Document deployment process in `docs/deployment.md`

---

### TASK-008: CI/CD Pipeline Setup
**Phase:** 1  
**Type:** Infra  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-006, TASK-007  
**Description:**
Set up GitHub Actions for automated testing and deployment of frontend and backend.

**Acceptance Criteria:**
- [ ] GitHub Actions workflow for frontend (Vercel)
- [ ] GitHub Actions workflow for backend (ECS)
- [ ] Automated tests run on PR
- [ ] Deployment to staging on merge to `develop`
- [ ] Deployment to production on merge to `main`
- [ ] Secrets stored in GitHub Secrets

**Technical Notes:**
- Use GitHub Actions for both repos
- Frontend auto-deploys via Vercel
- Backend deploys via AWS ECR + ECS
- Run linting and tests before deployment

---

### Authentication

### TASK-009: Clerk Setup & Configuration
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** None  
**Description:**
Set up Clerk account, configure authentication settings, and create development/production instances.

**Acceptance Criteria:**
- [ ] Clerk account created
- [ ] Development instance configured
- [ ] Production instance configured
- [ ] Email/password authentication enabled
- [ ] Google OAuth enabled
- [ ] Webhook endpoint configured
- [ ] API keys stored in Secrets Manager

**Technical Notes:**
- Use Clerk's Next.js SDK
- Webhook URL: `/api/auth/webhook`
- Store `clerk_id` mapping in PostgreSQL

---

### TASK-010: Frontend Auth Integration
**Phase:** 1  
**Type:** Frontend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-009  
**Description:**
Integrate Clerk authentication in Next.js frontend with protected routes.

**Acceptance Criteria:**
- [ ] Clerk provider configured in app
- [ ] Sign-in page created
- [ ] Sign-up page created
- [ ] Protected route middleware implemented
- [ ] User session accessible throughout app
- [ ] Sign-out functionality working

**Technical Notes:**
- Use `@clerk/nextjs` package
- Protect `/app/(dashboard)/*` routes
- Public routes: `/`, `/pricing`, `/sign-in`, `/sign-up`

---

### TASK-011: Backend Auth Middleware
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-009  
**Description:**
Create FastAPI middleware to verify Clerk JWT tokens and extract user information.

**Acceptance Criteria:**
- [ ] JWT verification middleware implemented
- [ ] User ID extraction from token
- [ ] Unauthorized requests rejected (401)
- [ ] User context available in endpoints
- [ ] Error handling for expired tokens

**Technical Notes:**
- Use `python-jose` for JWT verification
- Verify using Clerk's public JWKS
- Cache JWKS for performance

---

### TASK-012: User Sync Webhook
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 2 hours  
**Dependencies:** TASK-011  
**Description:**
Implement webhook endpoint to sync user data from Clerk to PostgreSQL.

**Acceptance Criteria:**
- [ ] Webhook endpoint: `POST /api/auth/webhook`
- [ ] Webhook signature verification
- [ ] User created/updated/deleted events handled
- [ ] User record created in PostgreSQL
- [ ] Idempotent handling of events

**Technical Notes:**
- Verify webhook signature using Clerk secret
- Create `users` table entry on `user.created`
- Update on `user.updated`, delete on `user.deleted`

---

### TASK-013: User Onboarding Flow
**Phase:** 1  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-010  
**Description:**
Create onboarding flow for new users to set preferences and create first workspace.

**Acceptance Criteria:**
- [ ] Welcome screen after sign-up
- [ ] Language preference selection (English/Hindi)
- [ ] Auto-create default workspace
- [ ] Redirect to dashboard after onboarding
- [ ] Skip option for returning users

**Technical Notes:**
- Check if user has workspaces, skip if yes
- Store language preference in user settings
- Default workspace name: "My Workspace"

---

### Workspace Management

### TASK-014: Database Schema - Workspaces
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 2 hours  
**Dependencies:** TASK-004  
**Description:**
Create database tables for workspaces, folders, files, and related entities.

**Acceptance Criteria:**
- [ ] `workspaces` table created
- [ ] `folders` table created with parent_id for hierarchy
- [ ] `files` table created with S3 reference
- [ ] Foreign key constraints configured
- [ ] Indexes on frequently queried columns
- [ ] Migration scripts created

**Technical Notes:**
- Use Alembic for migrations
- Add `created_at`, `updated_at` timestamps
- Add soft delete column `deleted_at` for workspaces/folders

---

### TASK-015: Workspace CRUD API
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-014  
**Description:**
Implement REST API endpoints for workspace management.

**Acceptance Criteria:**
- [ ] `GET /api/workspaces` - List user's workspaces
- [ ] `POST /api/workspaces` - Create workspace
- [ ] `GET /api/workspaces/:id` - Get workspace details
- [ ] `PATCH /api/workspaces/:id` - Update workspace
- [ ] `DELETE /api/workspaces/:id` - Delete workspace
- [ ] Proper authorization checks

**Technical Notes:**
- Return 403 if user doesn't own workspace
- Soft delete (set `deleted_at`)
- Return folder tree with workspace details

---

### TASK-016: Folder CRUD API
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-015  
**Description:**
Implement REST API endpoints for folder management with hierarchy support.

**Acceptance Criteria:**
- [ ] `GET /api/workspaces/:id/folders` - List folders (tree structure)
- [ ] `POST /api/workspaces/:id/folders` - Create folder
- [ ] `PATCH /api/folders/:id` - Update folder (rename, move)
- [ ] `DELETE /api/folders/:id` - Delete folder
- [ ] Recursive delete of subfolders and files
- [ ] Authorization checks

**Technical Notes:**
- Use recursive CTE for folder tree queries
- Prevent circular references in parent_id
- Cascade delete to files (or block if not empty)

---

### TASK-017: Frontend Workspace Selector
**Phase:** 1  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-015  
**Description:**
Create workspace selector component in dashboard header.

**Acceptance Criteria:**
- [ ] Dropdown showing all workspaces
- [ ] Active workspace highlighted
- [ ] Switch workspace functionality
- [ ] Create new workspace button
- [ ] Workspace stored in local state

**Technical Notes:**
- Use Zustand or Context for workspace state
- Persist selected workspace in localStorage
- Show workspace name in header

---

### TASK-018: Frontend Folder Tree Component
**Phase:** 1  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-016  
**Description:**
Create collapsible folder tree component for file navigation.

**Acceptance Criteria:**
- [ ] Tree view with expand/collapse
- [ ] Create folder action
- [ ] Rename folder action
- [ ] Delete folder action (with confirmation)
- [ ] Move folder via drag-and-drop
- [ ] Right-click context menu

**Technical Notes:**
- Use shadcn/ui Tree component or build custom
- Show file count per folder
- Highlight selected folder

---

### TASK-019: Frontend Workspace Settings Page
**Phase:** 1  
**Type:** Frontend  
**Priority:** P2 (medium)  
**Estimate:** 3 hours  
**Dependencies:** TASK-017  
**Description:**
Create settings page for workspace configuration.

**Acceptance Criteria:**
- [ ] Workspace name editing
- [ ] Workspace deletion (with confirmation)
- [ ] Usage statistics display
- [ ] Member list (Phase 3 feature, UI only)

**Technical Notes:**
- Route: `/workspace/settings`
- Show storage used, file count, agent count
- Confirm before delete with "type workspace name" verification

---

### TASK-020: Frontend Dashboard Layout
**Phase:** 1  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-017, TASK-018  
**Description:**
Create main dashboard layout with sidebar, header, and content area.

**Acceptance Criteria:**
- [ ] Responsive layout (mobile/desktop)
- [ ] Collapsible sidebar
- [ ] Header with workspace selector and user menu
- [ ] Navigation: Chat, Files, Agents, Integrations
- [ ] Consistent styling with shadcn/ui

**Technical Notes:**
- Use Next.js App Router layout
- Sidebar width: 256px desktop, 100% mobile
- Header height: 64px
- Use Tailwind CSS for responsive design

---

### TASK-021: Database Schema - Usage Tracking
**Phase:** 1  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-014  
**Description:**
Create usage tracking table for billing and rate limiting.

**Acceptance Criteria:**
- [ ] `usage` table created
- [ ] Daily aggregation by user
- [ ] Track: input_tokens, output_tokens, files_uploaded, messages_sent
- [ ] Indexes for fast queries by user and date

**Technical Notes:**
- Use `date` column (not timestamp) for aggregation
- Create function to increment counters
- Add to all chat and upload endpoints

---

### File Management

### TASK-022: File Upload API - Presigned URLs
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-003, TASK-016  
**Description:**
Create API endpoint to generate presigned S3 URLs for direct file uploads from browser.

**Acceptance Criteria:**
- [ ] `POST /api/folders/:id/files/upload-url` endpoint
- [ ] Generate presigned POST URL for S3
- [ ] Validate file size and type
- [ ] Return URL and metadata
- [ ] Create file record in database (status: pending)

**Technical Notes:**
- Use boto3 `generate_presigned_post()`
- Max file size: 100MB (Free), 500MB (Paid)
- Allowed types: pdf, txt, doc, docx, csv, xlsx, md
- S3 key format: `{user_id}/{workspace_id}/{file_id}-{filename}`

---

### TASK-023: Frontend File Upload Component
**Phase:** 1  
**Type:** Frontend  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-022  
**Description:**
Create drag-and-drop file upload component with progress tracking.

**Acceptance Criteria:**
- [ ] Drag-and-drop zone
- [ ] File picker button
- [ ] Multiple file selection
- [ ] Upload progress bar per file
- [ ] Error handling and display
- [ ] Success notification

**Technical Notes:**
- Use `react-dropzone` library
- Upload directly to S3 using presigned URL
- Show file size and type before upload
- Validate on client side first

---

### TASK-024: File Upload Callback API
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 2 hours  
**Dependencies:** TASK-022  
**Description:**
Create callback endpoint to confirm successful S3 upload and trigger vectorization.

**Acceptance Criteria:**
- [ ] `POST /api/files/:id/confirm` endpoint
- [ ] Verify file exists in S3
- [ ] Update file status to 'processing'
- [ ] Trigger vectorization job (async)
- [ ] Return file details

**Technical Notes:**
- Check S3 object exists using `head_object()`
- Enqueue vectorization task (use Celery or SQS)
- Update `vector_status` to 'processing'

---

### TASK-025: File List API
**Phase:** 1  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-024  
**Description:**
Create API endpoint to list files in a folder with pagination.

**Acceptance Criteria:**
- [ ] `GET /api/folders/:id/files` endpoint
- [ ] Pagination support (limit, offset)
- [ ] Sort by: name, date, size
- [ ] Filter by: type, status
- [ ] Return file metadata and vectorization status

**Technical Notes:**
- Default limit: 50 files
- Include file count in response metadata
- Optimize query with proper indexes

---

### TASK-026: File Download API
**Phase:** 1  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-024  
**Description:**
Create API endpoint to generate presigned download URLs.

**Acceptance Criteria:**
- [ ] `GET /api/files/:id/download` endpoint
- [ ] Generate presigned GET URL for S3
- [ ] Authorization check
- [ ] Return redirect or presigned URL
- [ ] URL expires in 1 hour

**Technical Notes:**
- Use boto3 `generate_presigned_url()` with `get_object`
- Set content-disposition header for download
- Log download events for analytics

---

### TASK-027: File Delete API
**Phase:** 1  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-024  
**Description:**
Create API endpoint to delete files from S3 and database.

**Acceptance Criteria:**
- [ ] `DELETE /api/files/:id` endpoint
- [ ] Delete from S3
- [ ] Delete from database
- [ ] Delete vectors from Qdrant
- [ ] Authorization check
- [ ] Return success/error

**Technical Notes:**
- Use soft delete in database (set `deleted_at`)
- Async deletion from S3 and Qdrant
- Check if file is used by any agents

---

### TASK-028: Frontend File List Component
**Phase:** 1  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-025  
**Description:**
Create file list component with grid/list view and actions.

**Acceptance Criteria:**
- [ ] Grid and list view toggle
- [ ] File icons by type
- [ ] File size display
- [ ] Upload date display
- [ ] Vectorization status badge
- [ ] Actions: download, delete, rename
- [ ] Bulk selection and actions

**Technical Notes:**
- Use shadcn/ui Table component for list view
- Show thumbnails for images
- Color-coded status: pending (gray), processing (yellow), ready (green), error (red)

---

### TASK-029: Frontend File Details Panel
**Phase:** 1  
**Type:** Frontend  
**Priority:** P2 (medium)  
**Estimate:** 2 hours  
**Dependencies:** TASK-028  
**Description:**
Create side panel to show file details and metadata.

**Acceptance Criteria:**
- [ ] Opens on file click
- [ ] Shows: name, size, type, upload date
- [ ] Shows vectorization status
- [ ] Shows which agents have access
- [ ] Preview for text/PDF files
- [ ] Download and delete actions

**Technical Notes:**
- Use shadcn/ui Sheet component
- PDF preview using `react-pdf`
- Text preview with syntax highlighting

---

### TASK-030: File Type Parser - PDF
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-024  
**Description:**
Implement PDF text extraction for vectorization.

**Acceptance Criteria:**
- [ ] Extract text from PDF files
- [ ] Preserve structure (headings, paragraphs)
- [ ] Extract tables
- [ ] Handle multi-page documents
- [ ] Error handling for corrupted PDFs

**Technical Notes:**
- Use `pypdf` or `pdfplumber` library
- Extract metadata (title, author, page count)
- Chunk by page or semantically (max 1000 tokens per chunk)

---

### TASK-031: File Type Parser - Text/Markdown
**Phase:** 1  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-024  
**Description:**
Implement text and markdown file parsing for vectorization.

**Acceptance Criteria:**
- [ ] Parse .txt, .md files
- [ ] Preserve markdown structure
- [ ] Chunk by headings or paragraphs
- [ ] Handle different encodings (UTF-8, ASCII)

**Technical Notes:**
- Use `markdown` library for parsing
- Chunk size: ~1000 tokens
- Detect encoding with `chardet`

---

### Vectorization

### TASK-032: Embedding Service - AWS Titan
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-002  
**Description:**
Create service to generate embeddings using AWS Bedrock Titan Embeddings.

**Acceptance Criteria:**
- [ ] Function to generate embeddings for text
- [ ] Batch processing support
- [ ] Error handling and retries
- [ ] Rate limiting
- [ ] Caching for duplicate text

**Technical Notes:**
- Use `amazon.titan-embed-text-v1` model
- Batch size: 25 documents max per call
- Vector size: 1536 dimensions
- Cache in Redis for frequently queried texts

---

### TASK-033: Vectorization Worker - Setup
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-032  
**Description:**
Set up background worker for async vectorization jobs using Celery or SQS.

**Acceptance Criteria:**
- [ ] Worker service configured
- [ ] Task queue setup (Celery or SQS)
- [ ] Job retry logic
- [ ] Job status tracking
- [ ] Error logging

**Technical Notes:**
- Use Celery with Redis or AWS SQS
- Max retries: 3
- Exponential backoff on failures
- Update file `vector_status` throughout process

---

### TASK-034: Vectorization Pipeline
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-030, TASK-031, TASK-032, TASK-033  
**Description:**
Implement complete vectorization pipeline: parse → chunk → embed → store.

**Acceptance Criteria:**
- [ ] Parse file based on type
- [ ] Chunk text into smaller segments
- [ ] Generate embeddings for each chunk
- [ ] Store in Qdrant with metadata
- [ ] Update file status to 'ready' or 'error'
- [ ] Handle errors gracefully

**Technical Notes:**
- Chunk size: ~500 tokens with 50 token overlap
- Store metadata: file_id, user_id, chunk_index, page_number
- Use Qdrant payload for filtering
- Namespace: `user_{user_id}`

---

### TASK-035: Qdrant Integration
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-005  
**Description:**
Create service layer for Qdrant operations (insert, search, delete).

**Acceptance Criteria:**
- [ ] Insert vectors with metadata
- [ ] Search by vector similarity
- [ ] Filter by metadata (user_id, file_id, folder_id)
- [ ] Delete by file_id
- [ ] Batch operations support

**Technical Notes:**
- Use `qdrant-client` Python library
- Collection name: `agentforge_docs`
- Use `scroll` for large deletions
- Set timeout: 30s for search

---

### TASK-036: Vectorization Status Monitoring
**Phase:** 1  
**Type:** Backend  
**Priority:** P2 (medium)  
**Estimate:** 2 hours  
**Dependencies:** TASK-034  
**Description:**
Create API endpoint to check vectorization status for files.

**Acceptance Criteria:**
- [ ] `GET /api/files/:id/vector-status` endpoint
- [ ] Return status: pending, processing, ready, error
- [ ] Return progress if available
- [ ] Return error message if failed

**Technical Notes:**
- Poll this endpoint from frontend
- Cache status for 10 seconds
- Return chunk count when ready

---

### TASK-037: Frontend Vectorization Status Display
**Phase:** 1  
**Type:** Frontend  
**Priority:** P2 (medium)  
**Estimate:** 2 hours  
**Dependencies:** TASK-036  
**Description:**
Show real-time vectorization status in file list and details.

**Acceptance Criteria:**
- [ ] Status badge in file list
- [ ] Progress indicator if processing
- [ ] Error tooltip with details
- [ ] Auto-refresh status every 5 seconds

**Technical Notes:**
- Use SWR or React Query for polling
- Stop polling once status is 'ready' or 'error'
- Show toast notification on completion

---

### General Chat

### TASK-038: Chat Service - Bedrock Integration
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-002  
**Description:**
Create service to interact with AWS Bedrock for chat completions with streaming.

**Acceptance Criteria:**
- [ ] Function to send messages to Claude Sonnet 4.5
- [ ] Streaming response support
- [ ] Token counting
- [ ] Error handling
- [ ] Cost tracking

**Technical Notes:**
- Use `boto3` with `bedrock-runtime`
- Model: `anthropic.claude-sonnet-4-5-v1`
- Stream using `invoke_model_with_response_stream()`
- Track input/output tokens in usage table

---

### TASK-039: Chat Sessions API
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-014  
**Description:**
Create API endpoints for chat session management.

**Acceptance Criteria:**
- [ ] `GET /api/chat/sessions` - List sessions
- [ ] `POST /api/chat/sessions` - Create session
- [ ] `GET /api/chat/sessions/:id` - Get session with messages
- [ ] `DELETE /api/chat/sessions/:id` - Delete session
- [ ] `PATCH /api/chat/sessions/:id` - Update title

**Technical Notes:**
- Auto-generate title from first message
- Paginate messages (50 per page)
- Sort sessions by `last_message_at` DESC

---

### TASK-040: Chat Message API - Streaming
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 5 hours  
**Dependencies:** TASK-038, TASK-039  
**Description:**
Create streaming endpoint for sending chat messages and receiving AI responses.

**Acceptance Criteria:**
- [ ] `POST /api/chat/sessions/:id/messages` endpoint
- [ ] Server-Sent Events (SSE) for streaming
- [ ] Save user message to database
- [ ] Stream AI response
- [ ] Save AI response to database
- [ ] Handle interruptions gracefully

**Technical Notes:**
- Use SSE for streaming: `Content-Type: text/event-stream`
- Send chunks as `data: {json}\n\n`
- End stream with `data: [DONE]\n\n`
- Use FastAPI `StreamingResponse`

---

### TASK-041: General Chat API (No Agent)
**Phase:** 1  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-040  
**Description:**
Create endpoint for general chat without agent or RAG context.

**Acceptance Criteria:**
- [ ] `POST /api/chat/general` endpoint
- [ ] No session required
- [ ] Basic rate limiting (20 messages/day for free users)
- [ ] Streaming response
- [ ] Hindi/English language support

**Technical Notes:**
- Use simple system prompt: "You are a helpful assistant."
- Check user plan and enforce rate limits
- Increment usage counters

---

### TASK-042: Frontend Chat Interface
**Phase:** 1  
**Type:** Frontend  
**Priority:** P0 (critical)  
**Estimate:** 6 hours  
**Dependencies:** TASK-040  
**Description:**
Create chat interface with message list, input, and streaming support.

**Acceptance Criteria:**
- [ ] Message list with user/assistant messages
- [ ] Auto-scroll to latest message
- [ ] Input field with send button
- [ ] Streaming response display (word by word)
- [ ] Code block syntax highlighting
- [ ] Markdown rendering
- [ ] Loading indicators

**Technical Notes:**
- Use EventSource API for SSE
- Use `react-markdown` for rendering
- Use `prism-react-renderer` for code highlighting
- Store messages in local state (Zustand)

---

### TASK-043: Frontend Chat Sidebar
**Phase:** 1  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-039  
**Description:**
Create chat session sidebar with list of conversations.

**Acceptance Criteria:**
- [ ] List of chat sessions
- [ ] Create new chat button
- [ ] Session titles (auto-generated)
- [ ] Active session highlighting
- [ ] Delete session action
- [ ] Search/filter sessions

**Technical Notes:**
- Group by date: Today, Yesterday, Last 7 days, Older
- Show preview of last message
- Confirm before delete

---

### TASK-044: Language Toggle
**Phase:** 1  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-042  
**Description:**
Add language toggle (English/Hindi) in chat interface and settings.

**Acceptance Criteria:**
- [ ] Language selector in header
- [ ] Persist preference in user settings
- [ ] Pass language to backend with messages
- [ ] Update system prompt based on language
- [ ] UI translations for basic elements

**Technical Notes:**
- Store in `users.language` column
- System prompt for Hindi: "You are a helpful assistant. Respond in Hindi (हिन्दी) unless asked otherwise."
- Use `next-intl` for UI translations

---

### Basic RAG

### TASK-045: RAG Search Service
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-035  
**Description:**
Create service to search user's documents using vector similarity.

**Acceptance Criteria:**
- [ ] Function to search Qdrant by query text
- [ ] Filter by user_id, folder_ids
- [ ] Return top K results with scores
- [ ] Include source metadata (file, page)
- [ ] Score threshold filtering

**Technical Notes:**
- Embed query using same model as documents
- Search in user's namespace only
- Default K: 5 results
- Score threshold: 0.7 (cosine similarity)
- Return: text, metadata, score

---

### TASK-046: RAG Context Builder
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-045  
**Description:**
Build RAG context from retrieved documents to include in chat prompt.

**Acceptance Criteria:**
- [ ] Format retrieved chunks into context string
- [ ] Include source citations
- [ ] Handle context length limits (max 10k tokens)
- [ ] Deduplicate similar chunks
- [ ] Order by relevance

**Technical Notes:**
- Format: "Source: {file_name} (Page {page})\n{text}\n\n"
- If context > 10k tokens, truncate least relevant chunks
- Prepend to system prompt

---

### TASK-047: RAG-Enhanced Chat Endpoint
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-040, TASK-046  
**Description:**
Modify chat endpoint to include RAG context when agent is specified.

**Acceptance Criteria:**
- [ ] Check if agent is provided
- [ ] Retrieve relevant documents
- [ ] Build RAG context
- [ ] Include in prompt
- [ ] Return sources with response
- [ ] Handle "no relevant documents" case

**Technical Notes:**
- Only search folders agent has access to
- If no results, proceed without RAG
- Include sources in response: `{message, sources: [{file_id, file_name, page}]}`

---

### TASK-048: Frontend Citation Display
**Phase:** 1  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-047  
**Description:**
Display source citations in chat interface for RAG responses.

**Acceptance Criteria:**
- [ ] Show source chips below AI message
- [ ] Click to view file details
- [ ] Show page number if available
- [ ] Deduplicate multiple citations from same file
- [ ] Hover to preview source text

**Technical Notes:**
- Use shadcn/ui Badge component
- Format: "📄 filename.pdf (p. 3)"
- Open file details panel on click

---

### TASK-049: RAG Quality Metrics
**Phase:** 1  
**Type:** Backend  
**Priority:** P2 (medium)  
**Estimate:** 2 hours  
**Dependencies:** TASK-047  
**Description:**
Log RAG retrieval metrics for quality monitoring.

**Acceptance Criteria:**
- [ ] Log query, results count, top score
- [ ] Log whether RAG was used
- [ ] Log response time
- [ ] Store in database or CloudWatch

**Technical Notes:**
- Use structured logging
- Track: query_embedding_time, search_time, context_build_time
- Create dashboard in CloudWatch

---

### TASK-050: RAG Feedback Loop (Optional)
**Phase:** 1  
**Type:** Backend  
**Priority:** P3 (low)  
**Estimate:** 3 hours  
**Dependencies:** TASK-047  
**Description:**
Add thumbs up/down for RAG responses to improve quality.

**Acceptance Criteria:**
- [ ] Thumbs up/down buttons in frontend
- [ ] API endpoint to record feedback
- [ ] Store feedback with message_id
- [ ] Optional comment field

**Technical Notes:**
- Table: `message_feedback (message_id, helpful, comment)`
- Use for future quality improvements
- No immediate action, just logging

---

### Pre-built Agents

### TASK-051: Agent Templates System
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-014  
**Description:**
Create system for defining and managing pre-built agent templates.

**Acceptance Criteria:**
- [ ] `agent_templates` table created
- [ ] Template definition structure (JSON)
- [ ] API to list available templates
- [ ] API to create agent from template
- [ ] Templates stored in code or DB

**Technical Notes:**
- Template includes: name, avatar, system_prompt, default_tools, description
- Store templates in `backend/templates/agents/`
- Load on app startup

---

### TASK-052: Pre-built Agent - PDF Analyzer
**Phase:** 1  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-051  
**Description:**
Create "PDF Analyzer" pre-built agent template.

**Acceptance Criteria:**
- [ ] Template defined with system prompt
- [ ] Tools: pdf_extract, summarize, search
- [ ] Description and use cases
- [ ] Icon: 📄

**Technical Notes:**
- System prompt: "You are a PDF analysis expert. Help users extract information, summarize content, and answer questions from PDF documents."
- Default tools: pdf_extract, summarize, web_search

---

### TASK-053: Pre-built Agent - Hindi Assistant
**Phase:** 1  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-051  
**Description:**
Create "Hindi Assistant" pre-built agent template.

**Acceptance Criteria:**
- [ ] Template with Hindi language setting
- [ ] System prompt in Hindi + English
- [ ] Tools: translate, tts (future)
- [ ] Description and use cases
- [ ] Icon: 🗣️

**Technical Notes:**
- System prompt: "आप एक सहायक हैं जो हिन्दी में बात करते हैं। You respond in Hindi and help with translations and general questions."
- Language: 'hi'

---

### TASK-054: Pre-built Agent - Data Analyst
**Phase:** 1  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-051  
**Description:**
Create "Data Analyst" pre-built agent template.

**Acceptance Criteria:**
- [ ] Template for CSV/Excel analysis
- [ ] Tools: csv_parse, calculate, generate_chart
- [ ] System prompt for data analysis
- [ ] Description and use cases
- [ ] Icon: 📊

**Technical Notes:**
- System prompt: "You are a data analyst. Help users understand their CSV and Excel data through analysis, calculations, and visualizations."
- Tools: csv_parse, calculate, generate_chart

---

### TASK-055: Frontend Agent Gallery
**Phase:** 1  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-051  
**Description:**
Create UI to browse and select pre-built agent templates.

**Acceptance Criteria:**
- [ ] Grid of agent cards
- [ ] Agent name, icon, description
- [ ] "Use Template" button
- [ ] Preview agent capabilities
- [ ] Filter/search agents

**Technical Notes:**
- Route: `/agents/templates`
- Use shadcn/ui Card component
- Show tags: "Data", "PDF", "Hindi", etc.

---

### TASK-056: Agent Creation from Template
**Phase:** 1  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-054, TASK-055  
**Description:**
API endpoint to create user agent instance from template.

**Acceptance Criteria:**
- [ ] `POST /api/agents/from-template/:template_id`
- [ ] Copy template settings to user's agent
- [ ] Allow name customization
- [ ] Link to user's workspace
- [ ] Set default folder access (all folders)

**Technical Notes:**
- User can modify after creation
- Store `template_id` for reference
- Auto-enable tools from template

---

### TASK-057: Basic Tool Execution - PDF Extract
**Phase:** 1  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-030  
**Description:**
Implement tool execution for `pdf_extract` tool.

**Acceptance Criteria:**
- [ ] Tool registered in registry
- [ ] Function to extract text from PDF by file_id
- [ ] Support page range parameter
- [ ] Return formatted text
- [ ] Error handling

**Technical Notes:**
- Reuse PDF parser from vectorization
- Parameters: `{file_id: string, pages?: string}`
- Return: `{text: string, page_count: int}`

---

### TASK-058: Basic Tool Execution - Summarize
**Phase:** 1  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-038  
**Description:**
Implement tool execution for `summarize` tool.

**Acceptance Criteria:**
- [ ] Tool registered in registry
- [ ] Function to summarize text using Bedrock
- [ ] Support length parameter (short, medium, long)
- [ ] Return summary

**Technical Notes:**
- Use Claude for summarization
- Parameters: `{text: string, length?: string}`
- System prompt: "Summarize the following text concisely."

---

### TASK-059: Tool Calling in Chat
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 5 hours  
**Dependencies:** TASK-057, TASK-058  
**Description:**
Integrate tool calling into chat flow with Bedrock function calling.

**Acceptance Criteria:**
- [ ] Send available tools to Bedrock
- [ ] Detect tool calls in response
- [ ] Execute requested tools
- [ ] Send results back to Bedrock
- [ ] Continue conversation
- [ ] Stream final response

**Technical Notes:**
- Use Claude's tool use format
- Handle multiple tool calls in sequence
- Timeout: 30s per tool execution
- Show tool calls in chat (frontend)

---

### Landing Page

### TASK-060: Landing Page - Hero Section
**Phase:** 1  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-006  
**Description:**
Create landing page hero section with value proposition.

**Acceptance Criteria:**
- [ ] Compelling headline and subheadline
- [ ] CTA button (Sign up / Try for free)
- [ ] Hero image or illustration
- [ ] Responsive design
- [ ] Smooth animations

**Technical Notes:**
- Route: `/` (public)
- Use Tailwind CSS + Framer Motion for animations
- Headline: "Your AI team that knows YOUR stuff"

---

### TASK-061: Landing Page - Features Section
**Phase:** 1  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-060  
**Description:**
Create features section showcasing key capabilities.

**Acceptance Criteria:**
- [ ] 3-4 key features with icons
- [ ] Upload documents, Create agents, Connect integrations
- [ ] Hindi language support highlight
- [ ] Visuals/screenshots

**Technical Notes:**
- Use feature cards with icons
- Icons from Lucide React
- Show example use cases

---

### TASK-062: Landing Page - Pricing Section
**Phase:** 1  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-060  
**Description:**
Create pricing section with plan comparison.

**Acceptance Criteria:**
- [ ] 4 plan tiers: Free, Starter, Pro, Team
- [ ] Feature comparison table
- [ ] Pricing in INR
- [ ] CTA buttons for each plan
- [ ] Highlight recommended plan

**Technical Notes:**
- Use shadcn/ui Card components
- Monthly pricing displayed
- Link to Stripe checkout (Phase 1 end)

---

### TASK-063: Landing Page - Footer
**Phase:** 1  
**Type:** Frontend  
**Priority:** P2 (medium)  
**Estimate:** 2 hours  
**Dependencies:** TASK-060  
**Description:**
Create footer with links and legal pages.

**Acceptance Criteria:**
- [ ] Links: About, Contact, Pricing, Docs
- [ ] Legal: Privacy Policy, Terms of Service
- [ ] Social media links
- [ ] Copyright notice

**Technical Notes:**
- Simple static footer
- Legal pages can be placeholder for MVP

---

### Stripe Integration

### TASK-064: Stripe Account Setup
**Phase:** 1  
**Type:** Infra  
**Priority:** P0 (critical)  
**Estimate:** 2 hours  
**Dependencies:** None  
**Description:**
Set up Stripe account and create products/prices for plans.

**Acceptance Criteria:**
- [ ] Stripe account created
- [ ] Test mode enabled
- [ ] Products created: Starter, Pro, Team
- [ ] Prices configured in INR
- [ ] Webhooks configured

**Technical Notes:**
- Create recurring monthly products
- Store product/price IDs in config
- Use test keys for development

---

### TASK-065: Stripe Checkout Integration
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-064  
**Description:**
Create API endpoint to generate Stripe Checkout sessions.

**Acceptance Criteria:**
- [ ] `POST /api/billing/checkout` endpoint
- [ ] Create Stripe checkout session
- [ ] Return session URL
- [ ] Handle success/cancel URLs
- [ ] Store customer_id in database

**Technical Notes:**
- Use Stripe Python SDK
- Success URL: `/billing/success`
- Cancel URL: `/billing/cancel`
- Pass `user_id` in metadata

---

### TASK-066: Stripe Webhook Handler
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-065  
**Description:**
Implement webhook handler for Stripe events (subscription lifecycle).

**Acceptance Criteria:**
- [ ] `POST /api/billing/webhook` endpoint
- [ ] Verify webhook signature
- [ ] Handle: checkout.session.completed
- [ ] Handle: customer.subscription.updated
- [ ] Handle: customer.subscription.deleted
- [ ] Update user plan in database

**Technical Notes:**
- Use Stripe webhook signature verification
- Update `users.plan` column
- Log all events for debugging

---

### TASK-067: Frontend Billing Page
**Phase:** 1  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-065  
**Description:**
Create billing page showing current plan and upgrade options.

**Acceptance Criteria:**
- [ ] Display current plan
- [ ] Upgrade/downgrade buttons
- [ ] Billing history (future)
- [ ] Cancel subscription button
- [ ] Redirect to Stripe Checkout

**Technical Notes:**
- Route: `/billing`
- Show usage stats (messages, storage)
- Link to Stripe Customer Portal

---

### TASK-068: Stripe Customer Portal Integration
**Phase:** 1  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-066  
**Description:**
Create endpoint to generate Stripe Customer Portal links for self-service.

**Acceptance Criteria:**
- [ ] `POST /api/billing/portal` endpoint
- [ ] Generate portal session
- [ ] Return portal URL
- [ ] Handle return URL

**Technical Notes:**
- Portal allows: update payment method, cancel subscription, view invoices
- Return URL: `/billing`

---

### TASK-069: Plan Enforcement Middleware
**Phase:** 1  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-066  
**Description:**
Create middleware to enforce plan limits (rate limiting, feature access).

**Acceptance Criteria:**
- [ ] Check user plan before operations
- [ ] Enforce message limits per day
- [ ] Enforce file upload limits
- [ ] Enforce agent count limits
- [ ] Return 402 (Payment Required) if exceeded

**Technical Notes:**
- Check `usage` table for daily limits
- Cache plan limits in Redis
- Return clear error messages with upgrade CTA

---

---

## Phase 2: Custom Agents (Weeks 7-10)

### Agent Builder UI

### TASK-070: Database Schema - Agents Extended
**Phase:** 2  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 2 hours  
**Dependencies:** TASK-014  
**Description:**
Extend agent schema with custom settings and permissions.

**Acceptance Criteria:**
- [ ] `agents` table updated with new columns
- [ ] `agent_folders` table for folder access
- [ ] `agent_tools` table for tool configuration
- [ ] Migration scripts created

**Technical Notes:**
- Add columns: description, color, custom_instructions
- Add JSONB column for advanced settings

---

### TASK-071: Agent Builder - Basic Info Form
**Phase:** 2  
**Type:** Frontend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-070  
**Description:**
Create form for basic agent information (name, avatar, description).

**Acceptance Criteria:**
- [ ] Name input (required)
- [ ] Avatar picker (emoji or image)
- [ ] Description textarea
- [ ] Color picker for theme
- [ ] Save/cancel actions

**Technical Notes:**
- Route: `/agents/new` or `/agents/:id/edit`
- Use shadcn/ui Form components
- Emoji picker: `emoji-picker-react`

---

### TASK-072: Agent Builder - System Prompt Editor
**Phase:** 2  
**Type:** Frontend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-071  
**Description:**
Create system prompt editor with templates and preview.

**Acceptance Criteria:**
- [ ] Large textarea for system prompt
- [ ] Character counter
- [ ] Template suggestions
- [ ] Preview mode
- [ ] Tips/best practices

**Technical Notes:**
- Use Monaco Editor or simple textarea
- Max length: 5000 characters
- Show examples: "You are a helpful assistant that specializes in..."

---

### TASK-073: Agent Builder - Folder Access Selector
**Phase:** 2  
**Type:** Frontend  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-072  
**Description:**
Create UI to select which folders agent can access for RAG.

**Acceptance Criteria:**
- [ ] Checkbox tree of folders
- [ ] Select all / none buttons
- [ ] Show file count per folder
- [ ] Permissions preview

**Technical Notes:**
- Fetch folders from workspace
- Store selected folder IDs
- API: `PATCH /api/agents/:id/folders`

---

### TASK-074: Agent Builder - Tool Configuration
**Phase:** 2  
**Type:** Frontend  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-073  
**Description:**
Create UI to enable/disable tools and configure tool settings.

**Acceptance Criteria:**
- [ ] List of available tools with toggles
- [ ] Tool descriptions and examples
- [ ] Tool-specific configuration (if needed)
- [ ] Preview enabled tools

**Technical Notes:**
- Show all tools from registry
- Group by category: Data, Analysis, Integration, etc.
- Store in `agent_tools` table

---

### TASK-075: Agent Builder - Language Selection
**Phase:** 2  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-074  
**Description:**
Add language preference selector for agent responses.

**Acceptance Criteria:**
- [ ] Dropdown: English, Hindi, Auto-detect
- [ ] Explanation of language setting
- [ ] Preview system prompt changes

**Technical Notes:**
- Store in `agents.language` column
- Append to system prompt: "Respond in {language}"

---

### TASK-076: Agent CRUD API - Extended
**Phase:** 2  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-070  
**Description:**
Extend agent API to support custom configuration.

**Acceptance Criteria:**
- [ ] Create agent with all new fields
- [ ] Update agent configuration
- [ ] Validate system prompt length
- [ ] Validate folder access permissions
- [ ] Enable/disable tools

**Technical Notes:**
- Endpoint: `POST /api/agents` with full config
- Validate user owns folders
- Limit: max 20 agents per user (Free: 1)

---

### TASK-077: Frontend Agent Dashboard
**Phase:** 2  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-076  
**Description:**
Create dashboard to view and manage all user agents.

**Acceptance Criteria:**
- [ ] Grid of agent cards
- [ ] Agent name, avatar, description
- [ ] Edit/delete/clone actions
- [ ] Create new agent button
- [ ] Filter by template source

**Technical Notes:**
- Route: `/agents`
- Show usage stats per agent (messages, last used)
- Quick actions menu

---

### Google Calendar Integration

### TASK-078: Google OAuth Setup
**Phase:** 2  
**Type:** Infra  
**Priority:** P0 (critical)  
**Estimate:** 2 hours  
**Dependencies:** None  
**Description:**
Set up Google Cloud Project and OAuth credentials for Calendar/Drive.

**Acceptance Criteria:**
- [ ] Google Cloud Project created
- [ ] OAuth consent screen configured
- [ ] OAuth 2.0 credentials created
- [ ] Scopes configured: calendar.readonly, calendar.events
- [ ] Redirect URIs configured

**Technical Notes:**
- Use OAuth 2.0 Web Application type
- Redirect URI: `https://agentforge.com/api/integrations/google/callback`
- Store client ID/secret in Secrets Manager

---

### TASK-079: Google Calendar OAuth Flow - Backend
**Phase:** 2  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-078  
**Description:**
Implement OAuth flow to connect Google Calendar.

**Acceptance Criteria:**
- [ ] `GET /api/integrations/google/auth` - Initiate OAuth
- [ ] `GET /api/integrations/google/callback` - Handle callback
- [ ] Exchange code for tokens
- [ ] Store encrypted tokens in database
- [ ] Handle token refresh

**Technical Notes:**
- Use `google-auth` library
- Store refresh token encrypted
- Set up automatic token refresh before expiry

---

### TASK-080: Google Calendar OAuth Flow - Frontend
**Phase:** 2  
**Type:** Frontend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-079  
**Description:**
Create UI to connect Google Calendar account.

**Acceptance Criteria:**
- [ ] "Connect Google Calendar" button
- [ ] OAuth popup window
- [ ] Handle success/failure
- [ ] Show connected account
- [ ] Disconnect option

**Technical Notes:**
- Route: `/integrations`
- Open OAuth in popup: `window.open()`
- Show scopes being requested

---

### TASK-081: Google Calendar Tools - List Events
**Phase:** 2  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-079  
**Description:**
Implement tool to list calendar events.

**Acceptance Criteria:**
- [ ] Tool: `gcal_list_events`
- [ ] Parameters: date_start, date_end, calendar_id
- [ ] Return: event list with details
- [ ] Handle pagination

**Technical Notes:**
- Use Google Calendar API v3
- Default: next 7 days
- Return: title, start, end, location, attendees

---

### TASK-082: Google Calendar Tools - Create Event
**Phase:** 2  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-081  
**Description:**
Implement tool to create calendar events.

**Acceptance Criteria:**
- [ ] Tool: `gcal_create_event`
- [ ] Parameters: title, start, end, description, attendees
- [ ] Create event in default calendar
- [ ] Return: event_id, link

**Technical Notes:**
- Validate datetime formats
- Support timezone handling
- Send notifications to attendees (optional parameter)

---

### TASK-083: Google Calendar Agent Template
**Phase:** 2  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-082  
**Description:**
Create "Calendar Assistant" pre-built agent.

**Acceptance Criteria:**
- [ ] Template with calendar-specific prompt
- [ ] Tools: gcal_list_events, gcal_create_event
- [ ] Description and use cases
- [ ] Icon: 📅

**Technical Notes:**
- System prompt: "You are a calendar assistant. Help users manage their schedule, create events, and check availability."

---

### Google Drive Integration

### TASK-084: Google Drive OAuth Scopes
**Phase:** 2  
**Type:** Infra  
**Priority:** P0 (critical)  
**Estimate:** 1 hour  
**Dependencies:** TASK-078  
**Description:**
Add Google Drive scopes to OAuth consent screen.

**Acceptance Criteria:**
- [ ] Scopes added: drive.readonly, drive.file
- [ ] OAuth consent screen updated

**Technical Notes:**
- Reuse same OAuth client
- Scopes: `https://www.googleapis.com/auth/drive.readonly`

---

### TASK-085: Google Drive File Sync
**Phase:** 2  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 5 hours  
**Dependencies:** TASK-084  
**Description:**
Implement Drive file import into workspace folders.

**Acceptance Criteria:**
- [ ] List files from Drive
- [ ] Download and import to S3
- [ ] Create file records in database
- [ ] Trigger vectorization
- [ ] Handle incremental sync

**Technical Notes:**
- Use Drive API v3
- Support folder selection
- Sync only supported file types
- Store Drive file ID for updates

---

### TASK-086: Frontend Google Drive Connection
**Phase:** 2  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-085  
**Description:**
Create UI to connect Drive and select folders to sync.

**Acceptance Criteria:**
- [ ] "Connect Google Drive" button
- [ ] OAuth flow
- [ ] Drive folder selector
- [ ] Sync status display
- [ ] Manual sync button

**Technical Notes:**
- Show folder tree from Drive
- Checkbox selection
- Sync runs in background

---

### TASK-087: Drive File Sync Monitoring
**Phase:** 2  
**Type:** Backend  
**Priority:** P2 (medium)  
**Estimate:** 3 hours  
**Dependencies:** TASK-085  
**Description:**
Create background job for periodic Drive sync.

**Acceptance Criteria:**
- [ ] Scheduled job (every 6 hours)
- [ ] Check for new/updated files
- [ ] Download and vectorize
- [ ] Send notification to user if new files

**Technical Notes:**
- Use Celery beat or SQS scheduled tasks
- Check file `modifiedTime` in Drive
- Limit to paid plans only

---

### Custom API Integration

### TASK-088: Custom API Configuration Schema
**Phase:** 2  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-070  
**Description:**
Design and implement schema for custom API integrations.

**Acceptance Criteria:**
- [ ] Store: endpoint URL, method, headers, auth
- [ ] Support: API key, Bearer token, Basic auth
- [ ] Validate URL format
- [ ] Test connection on save

**Technical Notes:**
- Store in `integrations.config` JSONB
- Encrypt sensitive values (API keys)
- Support JSON and form-encoded requests

---

### TASK-089: Custom API Tool - Execute
**Phase:** 2  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-088  
**Description:**
Implement tool to call custom API endpoints.

**Acceptance Criteria:**
- [ ] Tool: `api_call`
- [ ] Parameters: endpoint_name, method, body
- [ ] Execute HTTP request
- [ ] Return response
- [ ] Error handling and retries

**Technical Notes:**
- Use `httpx` library
- Timeout: 30 seconds
- Max response size: 1MB
- Support GET, POST, PUT, DELETE

---

### TASK-090: Frontend Custom API Setup
**Phase:** 2  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-088  
**Description:**
Create UI to configure custom API integrations.

**Acceptance Criteria:**
- [ ] Form: name, URL, method, auth type
- [ ] Auth configuration (key/token input)
- [ ] Test connection button
- [ ] Save/edit/delete actions
- [ ] Usage examples

**Technical Notes:**
- Route: `/integrations/custom/new`
- Show example request/response
- Validate URL format on client side

---

### TASK-091: API Security - Rate Limiting
**Phase:** 2  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-089  
**Description:**
Add rate limiting to custom API calls to prevent abuse.

**Acceptance Criteria:**
- [ ] Max 100 API calls per day (Starter)
- [ ] Max 1000 API calls per day (Pro)
- [ ] Unlimited for Team plan
- [ ] Return 429 if exceeded

**Technical Notes:**
- Track in `usage` table
- Use Redis for real-time counting
- Reset at midnight UTC

---

### TASK-092: Integration Dashboard
**Phase:** 2  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-090  
**Description:**
Create dashboard to view and manage all integrations.

**Acceptance Criteria:**
- [ ] List of connected integrations
- [ ] Status: active, error, disconnected
- [ ] Edit/delete actions
- [ ] Usage stats per integration
- [ ] Reconnect OAuth if expired

**Technical Notes:**
- Route: `/integrations`
- Group by type: OAuth, Database, API
- Show last sync time for Drive

---

### Agent Sharing

### TASK-093: Agent Sharing - Public Link
**Phase:** 2  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-076  
**Description:**
Implement public agent sharing with unique links.

**Acceptance Criteria:**
- [ ] Generate unique share URL
- [ ] Toggle agent public/private
- [ ] Public agents accessible without auth
- [ ] Rate limiting for public agents
- [ ] Analytics: views, uses

**Technical Notes:**
- URL: `/a/{share_id}`
- Generate random share_id (8 chars)
- Add `is_public` column to agents
- Public agents have limited features (no file upload)

---

### TASK-094: Frontend Agent Sharing UI
**Phase:** 2  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-093  
**Description:**
Create UI to enable sharing and copy share link.

**Acceptance Criteria:**
- [ ] Toggle switch for public/private
- [ ] Copy share link button
- [ ] Preview how agent appears publicly
- [ ] Disable sharing button if needed

**Technical Notes:**
- In agent settings page
- Show QR code for share link
- Warning: "Anyone with link can use this agent"

---

### TASK-095: Public Agent Chat Page
**Phase:** 2  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-093  
**Description:**
Create public-facing page to chat with shared agents.

**Acceptance Criteria:**
- [ ] Minimal UI with chat interface
- [ ] No login required
- [ ] Rate limiting: 5 messages per session
- [ ] Branding: "Powered by AgentForge"
- [ ] CTA to sign up

**Technical Notes:**
- Route: `/a/{share_id}`
- Show agent name and description
- Use session ID for rate limiting
- Link to sign up page

---

---

## Phase 3: Power Features (Weeks 11-14)

### Database Connections

### TASK-096: Database Connection Schema
**Phase:** 3  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 2 hours  
**Dependencies:** TASK-088  
**Description:**
Design schema for storing database connection details.

**Acceptance Criteria:**
- [ ] Support PostgreSQL, MySQL
- [ ] Store: host, port, database, username, password
- [ ] Encrypt credentials
- [ ] Connection pooling configuration

**Technical Notes:**
- Store in `integrations` table
- Type: 'postgresql' or 'mysql'
- Encrypt password with Fernet
- Test connection on save

---

### TASK-097: Database Connection Proxy
**Phase:** 3  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 5 hours  
**Dependencies:** TASK-096  
**Description:**
Create secure proxy layer for database queries (read-only).

**Acceptance Criteria:**
- [ ] Connect to user's database
- [ ] Execute SELECT queries only
- [ ] Block: INSERT, UPDATE, DELETE, DROP
- [ ] Timeout: 30 seconds
- [ ] Max rows: 1000

**Technical Notes:**
- Use `sqlalchemy` for connections
- Parse SQL with `sqlparse` to detect writes
- Connection pooling with TTL

---

### TASK-098: Database Tool - Query Execution
**Phase:** 3  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-097  
**Description:**
Implement tool for agent to query user's database.

**Acceptance Criteria:**
- [ ] Tool: `db_query`
- [ ] Parameters: integration_id, query
- [ ] Execute read-only query
- [ ] Return: rows, column names
- [ ] Format results for LLM

**Technical Notes:**
- Convert results to JSON
- Limit: 1000 rows max
- Show query execution time

---

### TASK-099: Database Schema Inspector
**Phase:** 3  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-097  
**Description:**
Create tool to inspect database schema (tables, columns).

**Acceptance Criteria:**
- [ ] Tool: `db_schema`
- [ ] List all tables
- [ ] Show columns, types, primary keys
- [ ] Return formatted for LLM context

**Technical Notes:**
- Use SQLAlchemy reflection
- Cache schema for 1 hour
- Include in agent context automatically

---

### TASK-100: Frontend Database Connection UI
**Phase:** 3  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-096  
**Description:**
Create UI to configure database connections.

**Acceptance Criteria:**
- [ ] Form: type, host, port, database, credentials
- [ ] Test connection button
- [ ] Security warnings
- [ ] Save/edit/delete actions

**Technical Notes:**
- Route: `/integrations/database/new`
- Show read-only disclaimer
- Suggest creating read-only DB user

---

### TASK-101: Database Agent Template
**Phase:** 3  
**Type:** Backend  
**Priority:** P2 (medium)  
**Estimate:** 2 hours  
**Dependencies:** TASK-098  
**Description:**
Create "Database Analyst" pre-built agent.

**Acceptance Criteria:**
- [ ] Template for SQL analysis
- [ ] Tools: db_query, db_schema
- [ ] System prompt for SQL generation
- [ ] Icon: 🗄️

**Technical Notes:**
- System prompt: "You are a database analyst. Help users query and understand their data using SQL."

---

### TASK-102: Query History & Logging
**Phase:** 3  
**Type:** Backend  
**Priority:** P2 (medium)  
**Estimate:** 3 hours  
**Dependencies:** TASK-098  
**Description:**
Log all database queries for security and debugging.

**Acceptance Criteria:**
- [ ] Log: user_id, integration_id, query, rows_returned, duration
- [ ] Store in database
- [ ] API to view query history
- [ ] Admin dashboard (future)

**Technical Notes:**
- Table: `db_query_log`
- Retention: 30 days
- Show in integration settings

---

### TASK-103: Database Connection Testing
**Phase:** 3  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-097  
**Description:**
Create endpoint to test database connection before saving.

**Acceptance Criteria:**
- [ ] `POST /api/integrations/database/test`
- [ ] Attempt connection
- [ ] Run simple query: `SELECT 1`
- [ ] Return success/error

**Technical Notes:**
- Don't save credentials on test
- Timeout: 10 seconds
- Clear error messages

---

### SSH Execution

### TASK-104: SSH Connection Schema
**Phase:** 3  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 2 hours  
**Dependencies:** TASK-096  
**Description:**
Design schema for SSH server connections.

**Acceptance Criteria:**
- [ ] Store: host, port, username, password/key
- [ ] Encrypt credentials
- [ ] Support key-based and password auth

**Technical Notes:**
- Store in `integrations` table
- Type: 'ssh'
- Encrypt private keys with Fernet

---

### TASK-105: SSH Execution Service
**Phase:** 3  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 5 hours  
**Dependencies:** TASK-104  
**Description:**
Create service to execute SSH commands with security controls.

**Acceptance Criteria:**
- [ ] Connect via SSH
- [ ] Execute commands in isolated session
- [ ] Capture stdout/stderr
- [ ] Timeout: 60 seconds
- [ ] Blocklist: rm, sudo, shutdown, etc.

**Technical Notes:**
- Use `paramiko` library
- Sandbox execution (if possible)
- Log all commands

---

### TASK-106: SSH Approval Flow - Backend
**Phase:** 3  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-105  
**Description:**
Implement approval workflow for SSH commands.

**Acceptance Criteria:**
- [ ] Agent requests approval before execution
- [ ] Store pending approval in database
- [ ] User approves/rejects via API
- [ ] Execute on approval
- [ ] Timeout: 5 minutes

**Technical Notes:**
- Table: `ssh_approvals (command, status, user_id, expires_at)`
- Send push notification to user
- Return approval status to agent

---

### TASK-107: SSH Approval Flow - Frontend
**Phase:** 3  
**Type:** Frontend  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-106  
**Description:**
Create UI for users to approve/reject SSH commands.

**Acceptance Criteria:**
- [ ] Modal/notification when approval needed
- [ ] Show command to be executed
- [ ] Approve/reject buttons
- [ ] Show command history

**Technical Notes:**
- Use WebSocket for real-time notifications
- Show command preview with syntax highlighting
- Confirm before approval

---

### TASK-108: SSH Tool - Execute Command
**Phase:** 3  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-107  
**Description:**
Implement tool for agent to execute SSH commands.

**Acceptance Criteria:**
- [ ] Tool: `ssh_execute`
- [ ] Parameters: integration_id, command
- [ ] Request approval from user
- [ ] Wait for approval (or timeout)
- [ ] Execute and return output

**Technical Notes:**
- Max wait: 5 minutes
- Return: stdout, stderr, exit_code
- Block dangerous commands

---

### TASK-109: Frontend SSH Connection UI
**Phase:** 3  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-104  
**Description:**
Create UI to configure SSH connections.

**Acceptance Criteria:**
- [ ] Form: host, port, username, auth type
- [ ] Password or SSH key input
- [ ] Test connection button
- [ ] Security warnings
- [ ] Command allowlist/blocklist

**Technical Notes:**
- Route: `/integrations/ssh/new`
- Show example use cases
- Warn about security risks

---

### TASK-110: SSH Command History
**Phase:** 3  
**Type:** Backend  
**Priority:** P2 (medium)  
**Estimate:** 3 hours  
**Dependencies:** TASK-108  
**Description:**
Log all SSH commands for audit trail.

**Acceptance Criteria:**
- [ ] Log: user_id, integration_id, command, output, exit_code
- [ ] Store in database
- [ ] API to view command history
- [ ] Filter by date, status

**Technical Notes:**
- Table: `ssh_command_log`
- Retention: 90 days
- Show in integration settings

---

### TASK-111: SSH Agent Template
**Phase:** 3  
**Type:** Backend  
**Priority:** P2 (medium)  
**Estimate:** 2 hours  
**Dependencies:** TASK-108  
**Description:**
Create "DevOps Assistant" pre-built agent.

**Acceptance Criteria:**
- [ ] Template for server management
- [ ] Tools: ssh_execute
- [ ] System prompt for DevOps tasks
- [ ] Icon: 🖥️

**Technical Notes:**
- System prompt: "You are a DevOps assistant. Help users manage their servers, but always request approval before executing commands."

---

### Team Workspaces

### TASK-112: Team Workspace Schema
**Phase:** 3  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 3 hours  
**Dependencies:** TASK-014  
**Description:**
Extend workspace schema to support team members.

**Acceptance Criteria:**
- [ ] `workspace_members` table
- [ ] Roles: owner, admin, member, viewer
- [ ] Permissions per role
- [ ] Invitations table

**Technical Notes:**
- Add `team_id` column to workspaces
- Store role in `workspace_members`
- Support email invitations

---

### TASK-113: Team Member Invitation API
**Phase:** 3  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-112  
**Description:**
Implement API to invite team members to workspaces.

**Acceptance Criteria:**
- [ ] `POST /api/workspaces/:id/invite`
- [ ] Send email invitation
- [ ] Generate invite token
- [ ] Accept invitation endpoint
- [ ] List pending invitations

**Technical Notes:**
- Use email service (SendGrid or AWS SES)
- Invite expires in 7 days
- Check plan limits (Team plan only)

---

### TASK-114: Team Member Management API
**Phase:** 3  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-112  
**Description:**
Create API endpoints to manage team members.

**Acceptance Criteria:**
- [ ] `GET /api/workspaces/:id/members` - List members
- [ ] `PATCH /api/workspaces/:id/members/:user_id` - Update role
- [ ] `DELETE /api/workspaces/:id/members/:user_id` - Remove member
- [ ] Authorization checks

**Technical Notes:**
- Only owner can remove members
- Only owner/admin can change roles
- Owner cannot be removed

---

### TASK-115: Frontend Team Members Page
**Phase:** 3  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-114  
**Description:**
Create UI to manage team members in workspace.

**Acceptance Criteria:**
- [ ] List of team members with roles
- [ ] Invite member button
- [ ] Change role dropdown
- [ ] Remove member action
- [ ] Pending invitations list

**Technical Notes:**
- Route: `/workspace/team`
- Show member avatars and emails
- Confirm before removing members

---

### TASK-116: Role-Based Access Control
**Phase:** 3  
**Type:** Backend  
**Priority:** P0 (critical)  
**Estimate:** 4 hours  
**Dependencies:** TASK-112  
**Description:**
Implement RBAC for workspace resources.

**Acceptance Criteria:**
- [ ] Check role in all workspace endpoints
- [ ] Viewer: read-only access
- [ ] Member: read + create
- [ ] Admin: read + create + update
- [ ] Owner: full access
- [ ] Return 403 if unauthorized

**Technical Notes:**
- Middleware to check workspace membership
- Cache role checks in Redis
- Document permissions in `docs/rbac.md`

---

### TASK-117: Team Usage Tracking
**Phase:** 3  
**Type:** Backend  
**Priority:** P2 (medium)  
**Estimate:** 3 hours  
**Dependencies:** TASK-112  
**Description:**
Track usage per team member for billing and analytics.

**Acceptance Criteria:**
- [ ] Track messages sent per member
- [ ] Track files uploaded per member
- [ ] Aggregate usage for team
- [ ] API to view usage breakdown

**Technical Notes:**
- Store in `usage` table with `user_id`
- Show in team dashboard
- Limit based on team plan

---

### TASK-118: Team Billing
**Phase:** 3  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-112  
**Description:**
Extend Stripe integration for team plans with per-seat billing.

**Acceptance Criteria:**
- [ ] Charge per team member
- [ ] Update subscription on member add/remove
- [ ] Prorate charges
- [ ] Admin manages billing

**Technical Notes:**
- Use Stripe quantity-based subscriptions
- Update quantity on member changes
- Only owner can manage billing

---

### TASK-119: Frontend Team Dashboard
**Phase:** 3  
**Type:** Frontend  
**Priority:** P2 (medium)  
**Estimate:** 4 hours  
**Dependencies:** TASK-117  
**Description:**
Create team dashboard with usage and activity overview.

**Acceptance Criteria:**
- [ ] Team member list with activity
- [ ] Usage stats (messages, storage)
- [ ] Recent activity feed
- [ ] Agent usage by member

**Technical Notes:**
- Route: `/workspace/team/dashboard`
- Show charts with Recharts
- Update in real-time (WebSocket)

---

### Marketplace

### TASK-120: Agent Marketplace Schema
**Phase:** 3  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 2 hours  
**Dependencies:** TASK-093  
**Description:**
Create schema for agent marketplace listings.

**Acceptance Criteria:**
- [ ] `marketplace_agents` table
- [ ] Store: agent_id, category, tags, rating
- [ ] User ratings/reviews
- [ ] Install count tracking

**Technical Notes:**
- Link to public agents
- Categories: Productivity, Data, Finance, etc.
- Ratings: 1-5 stars

---

### TASK-121: Agent Publishing API
**Phase:** 3  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-120  
**Description:**
Create API to publish agent to marketplace.

**Acceptance Criteria:**
- [ ] `POST /api/marketplace/publish`
- [ ] Validate agent configuration
- [ ] Submit for review (optional)
- [ ] List/edit/unpublish endpoints

**Technical Notes:**
- Only paid users can publish
- Require description, tags, category
- Auto-approve for now (manual review later)

---

### TASK-122: Agent Marketplace Browse API
**Phase:** 3  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-121  
**Description:**
Create API to browse and search marketplace agents.

**Acceptance Criteria:**
- [ ] `GET /api/marketplace/agents` - Browse with pagination
- [ ] Filter by category, tags
- [ ] Sort by: popular, recent, rating
- [ ] Search by name/description
- [ ] Return agent details

**Technical Notes:**
- Use full-text search (PostgreSQL)
- Cache popular agents
- Return install count, rating

---

### TASK-123: Frontend Marketplace Page
**Phase:** 3  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 5 hours  
**Dependencies:** TASK-122  
**Description:**
Create marketplace UI to browse and install agents.

**Acceptance Criteria:**
- [ ] Grid of agent cards
- [ ] Filters: category, tags
- [ ] Search bar
- [ ] Agent detail modal
- [ ] Install/clone button
- [ ] Ratings display

**Technical Notes:**
- Route: `/marketplace`
- Show preview of agent
- Install = clone to user's workspace

---

### TASK-124: Agent Installation
**Phase:** 3  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-122  
**Description:**
Implement agent installation from marketplace.

**Acceptance Criteria:**
- [ ] `POST /api/marketplace/agents/:id/install`
- [ ] Clone agent to user's workspace
- [ ] Copy configuration (not files)
- [ ] Increment install count
- [ ] Return new agent instance

**Technical Notes:**
- User can modify after installation
- Don't share folder access or integrations
- Track source agent for updates

---

### TASK-125: Agent Ratings & Reviews
**Phase:** 3  
**Type:** Backend  
**Priority:** P2 (medium)  
**Estimate:** 3 hours  
**Dependencies:** TASK-120  
**Description:**
Implement ratings and reviews for marketplace agents.

**Acceptance Criteria:**
- [ ] `POST /api/marketplace/agents/:id/review`
- [ ] Rating: 1-5 stars
- [ ] Optional text review
- [ ] List reviews endpoint
- [ ] Average rating calculation

**Technical Notes:**
- Table: `marketplace_reviews`
- One review per user per agent
- Show on agent detail page

---

### API Access

### TASK-126: API Key Management
**Phase:** 3  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-014  
**Description:**
Create system for users to generate and manage API keys.

**Acceptance Criteria:**
- [ ] `api_keys` table
- [ ] Generate secure API keys
- [ ] List/create/revoke endpoints
- [ ] Last used timestamp
- [ ] Scopes/permissions

**Technical Notes:**
- Key format: `hap_` + random string (32 chars)
- Hash keys before storing
- Rate limiting per key

---

### TASK-127: API Authentication Middleware
**Phase:** 3  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-126  
**Description:**
Create middleware to authenticate requests using API keys.

**Acceptance Criteria:**
- [ ] Check `Authorization: Bearer <key>` header
- [ ] Validate key and get user
- [ ] Rate limiting per key
- [ ] Update last_used timestamp
- [ ] Return 401 if invalid

**Technical Notes:**
- Cache valid keys in Redis
- Rate limit: 1000 requests/day (Pro plan)
- Track usage for billing

---

### TASK-128: Public API Endpoints
**Phase:** 3  
**Type:** Backend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-127  
**Description:**
Create public API endpoints for developers.

**Acceptance Criteria:**
- [ ] `POST /v1/chat` - Send message to agent
- [ ] `POST /v1/files/upload` - Upload file
- [ ] `GET /v1/agents` - List agents
- [ ] `GET /v1/files` - List files
- [ ] Return JSON responses

**Technical Notes:**
- Version API: `/v1/`
- Document in OpenAPI format
- Use same backend logic as internal API

---

### TASK-129: API Documentation
**Phase:** 3  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 4 hours  
**Dependencies:** TASK-128  
**Description:**
Create API documentation site for developers.

**Acceptance Criteria:**
- [ ] Interactive API reference
- [ ] Authentication guide
- [ ] Code examples (Python, JS, cURL)
- [ ] Rate limits and pricing
- [ ] Changelog

**Technical Notes:**
- Use Redoc or Swagger UI
- Host at `/docs`
- Include example responses

---

### TASK-130: Frontend API Keys Page
**Phase:** 3  
**Type:** Frontend  
**Priority:** P1 (high)  
**Estimate:** 3 hours  
**Dependencies:** TASK-126  
**Description:**
Create UI to manage API keys.

**Acceptance Criteria:**
- [ ] List API keys with masked values
- [ ] Create new key button
- [ ] Revoke key action
- [ ] Show last used date
- [ ] Copy key to clipboard (only on creation)

**Technical Notes:**
- Route: `/settings/api-keys`
- Show key only once after creation
- Pro/Team plan feature only

---

## End of Task Breakdown

**Total Tasks:** 130  
**Estimated Hours:** 730-870 hours  
**Timeline:** 14 weeks (3-4 developers)

**Next Steps:**
1. Review and adjust priorities
2. Assign tasks to developers
3. Set up project tracking (Linear, Jira, or GitHub Projects)
4. Begin Phase 1 infrastructure setup

**Notes:**
- Tasks are designed to be 1-8 hours each for easy sprint planning
- Dependencies are marked - respect the order
- P0 tasks must be completed before moving forward
- Each task has clear acceptance criteria for QA
- Technical notes provide implementation guidance

**Revision History:**
- v1.0 (2026-02-12): Initial complete breakdown
