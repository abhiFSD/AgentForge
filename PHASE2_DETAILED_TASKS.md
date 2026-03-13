# AgentForge - Phase 2 Detailed Task Breakdown

**Version:** 1.0  
**Date:** February 12, 2026  
**Phase:** 2 (Weeks 7-10)  
**Focus:** Custom Agents, OAuth Integrations, Billing

---

## Summary Table

| Category | Tasks | Est. Hours | Priority |
|----------|-------|------------|----------|
| **Stripe Billing** | 18 | 52-60 | P0 |
| **Agent Builder UI** | 19 | 58-68 | P0 |
| **Google Calendar Integration** | 14 | 42-50 | P1 |
| **Google Drive Integration** | 13 | 38-46 | P1 |
| **Custom API Integration** | 11 | 32-38 | P1 |
| **Agent Sharing** | 9 | 26-32 | P2 |
| **TOTAL** | **84** | **248-294** | — |

---

## 1. Stripe Billing (18 Tasks)

### TASK-P2-001: Stripe Account Configuration
**Category:** Billing  
**Type:** Infra  
**Priority:** P0  
**Estimate:** 2 hours  
**Dependencies:** None

**Description:**
Set up Stripe account, configure products and pricing for all plans (Starter, Pro, Team), and enable webhook endpoints.

**Acceptance Criteria:**
- [ ] Stripe account created with business details
- [ ] Test mode enabled for development
- [ ] Production mode configured for launch
- [ ] Tax settings configured (GST for India)
- [ ] Email receipts enabled

**Technical Notes:**
- Use Stripe Dashboard to create products
- Configure both test and production environments
- Store API keys in AWS Secrets Manager
- Enable automatic tax collection if available

**Files to Create/Modify:**
- `docs/stripe-setup.md` - Setup documentation
- `.env.example` - Add STRIPE_SECRET_KEY, STRIPE_PUBLISHABLE_KEY, STRIPE_WEBHOOK_SECRET

---

### TASK-P2-002: Create Stripe Products & Prices
**Category:** Billing  
**Type:** Infra  
**Priority:** P0  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-001

**Description:**
Create recurring subscription products in Stripe for Starter (₹499/mo), Pro (₹1499/mo), and Team (₹3999/mo) plans.

**Acceptance Criteria:**
- [ ] Product created: "AgentForge Starter"
- [ ] Product created: "AgentForge Pro"
- [ ] Product created: "AgentForge Team"
- [ ] Prices configured in INR with monthly billing
- [ ] Price IDs documented for backend integration
- [ ] Annual pricing options created (with discount)

**Technical Notes:**
- Use Stripe Pricing Tables for easy management
- Set up metered billing for usage overages (future)
- Configure trial periods: 14 days for Starter/Pro

**Files to Create/Modify:**
- `backend/app/core/config.py` - Add STRIPE_PRICE_IDS constant
- `docs/stripe-products.md` - Document product/price IDs

---

### TASK-P2-003: Stripe Checkout Session API
**Category:** Billing  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-002

**Description:**
Create backend endpoint to generate Stripe Checkout sessions for plan purchases.

**Acceptance Criteria:**
- [ ] Endpoint: `POST /api/billing/create-checkout`
- [ ] Generate checkout session with correct price ID
- [ ] Set success URL: `/billing/success?session_id={CHECKOUT_SESSION_ID}`
- [ ] Set cancel URL: `/billing/cancel`
- [ ] Pass user metadata (user_id, plan) to Stripe
- [ ] Handle errors gracefully

**Technical Notes:**
- Use Stripe Python SDK: `stripe.checkout.Session.create()`
- Include customer email pre-filled
- Set mode to 'subscription'
- Allow promotional codes

**API Endpoints:**
- `POST /api/billing/create-checkout` - Create checkout session
  - Request: `{ "price_id": "price_xxx", "success_url": "...", "cancel_url": "..." }`
  - Response: `{ "checkout_url": "https://checkout.stripe.com/..." }`

**Files to Create/Modify:**
- `backend/app/api/v1/billing.py`
- `backend/app/services/billing_service.py`
- `backend/app/schemas/billing.py`

---

### TASK-P2-004: Stripe Customer Portal Integration
**Category:** Billing  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-003

**Description:**
Create endpoint to generate Stripe Customer Portal links for self-service subscription management.

**Acceptance Criteria:**
- [ ] Endpoint: `POST /api/billing/create-portal-session`
- [ ] Generate portal session for authenticated user
- [ ] Set return URL to `/billing`
- [ ] Handle users without Stripe customer ID
- [ ] Return portal URL

**Technical Notes:**
- Use `stripe.billing_portal.Session.create()`
- Customer Portal allows: update payment method, cancel subscription, view invoices
- Configure portal settings in Stripe Dashboard

**API Endpoints:**
- `POST /api/billing/create-portal-session`
  - Response: `{ "portal_url": "https://billing.stripe.com/..." }`

**Files to Create/Modify:**
- `backend/app/api/v1/billing.py`
- `backend/app/services/billing_service.py`

---

### TASK-P2-005: Stripe Webhook Handler - Setup
**Category:** Billing  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-003

**Description:**
Create webhook endpoint to receive and verify Stripe events.

**Acceptance Criteria:**
- [ ] Endpoint: `POST /api/billing/webhook`
- [ ] Verify webhook signature using Stripe secret
- [ ] Parse event type and data
- [ ] Log all received events
- [ ] Return 200 OK to Stripe
- [ ] Handle replay attacks (check event ID)

**Technical Notes:**
- Use `stripe.Webhook.construct_event()` for signature verification
- Store processed event IDs to prevent duplicates
- Use raw request body for signature verification
- Set endpoint URL in Stripe Dashboard: `https://api.agentforge.com/api/billing/webhook`

**API Endpoints:**
- `POST /api/billing/webhook` - Stripe webhook receiver

**Files to Create/Modify:**
- `backend/app/api/v1/billing.py`
- `backend/app/services/billing_service.py`
- `backend/app/models/billing.py` - Add `stripe_events` table for deduplication

---

### TASK-P2-006: Webhook Event - checkout.session.completed
**Category:** Billing  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-005

**Description:**
Handle checkout.session.completed event to activate user subscription.

**Acceptance Criteria:**
- [ ] Extract customer ID and subscription ID from event
- [ ] Update user record with stripe_customer_id, stripe_subscription_id
- [ ] Upgrade user plan to purchased tier
- [ ] Set plan_expires_at to subscription end date
- [ ] Send confirmation email to user
- [ ] Create audit log entry

**Technical Notes:**
- Event fires when checkout completes successfully
- Extract metadata: `event.data.object.metadata.user_id`
- Update `users.plan`, `users.stripe_customer_id`, `users.stripe_subscription_id`
- Handle trial periods

**Files to Create/Modify:**
- `backend/app/services/billing_service.py` - Add `handle_checkout_completed()`
- `backend/app/models/user.py` - Add stripe_customer_id, stripe_subscription_id columns

---

### TASK-P2-007: Webhook Event - customer.subscription.updated
**Category:** Billing  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-006

**Description:**
Handle subscription updates (plan changes, renewals, cancellations).

**Acceptance Criteria:**
- [ ] Detect plan upgrade/downgrade
- [ ] Update user plan in database
- [ ] Update plan_expires_at
- [ ] Handle subscription pause/resume
- [ ] Send email notification for plan changes
- [ ] Log changes in audit table

**Technical Notes:**
- Event fires on: renewal, plan change, cancellation (at period end)
- Check `event.data.object.items.data[0].price.id` for new plan
- Handle cancel_at_period_end flag

**Files to Create/Modify:**
- `backend/app/services/billing_service.py` - Add `handle_subscription_updated()`

---

### TASK-P2-008: Webhook Event - customer.subscription.deleted
**Category:** Billing  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-007

**Description:**
Handle subscription cancellation and downgrade user to Free plan.

**Acceptance Criteria:**
- [ ] Downgrade user to Free plan
- [ ] Clear stripe_subscription_id
- [ ] Retain stripe_customer_id for future purchases
- [ ] Send cancellation confirmation email
- [ ] Disable premium features immediately
- [ ] Archive user data if required

**Technical Notes:**
- Event fires when subscription is fully cancelled
- Keep user account active but downgrade features
- Offer re-subscription flow

**Files to Create/Modify:**
- `backend/app/services/billing_service.py` - Add `handle_subscription_deleted()`

---

### TASK-P2-009: Webhook Event - invoice.payment_succeeded
**Category:** Billing  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-007

**Description:**
Handle successful invoice payments for renewals.

**Acceptance Criteria:**
- [ ] Extract invoice details
- [ ] Update plan_expires_at to next billing date
- [ ] Send payment receipt email
- [ ] Log payment in billing_transactions table
- [ ] Reset monthly usage counters

**Technical Notes:**
- Event fires on successful recurring payment
- Extract invoice amount, currency, date
- Use invoice.subscription to link to user

**Files to Create/Modify:**
- `backend/app/services/billing_service.py` - Add `handle_payment_succeeded()`
- `backend/app/models/billing.py` - Add `billing_transactions` table

---

### TASK-P2-010: Webhook Event - invoice.payment_failed
**Category:** Billing  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-009

**Description:**
Handle failed payments and implement retry/grace period logic.

**Acceptance Criteria:**
- [ ] Detect payment failure
- [ ] Send payment failure email to user
- [ ] Set grace period (7 days)
- [ ] Downgrade to Free if grace period expires
- [ ] Log failure reason
- [ ] Trigger Stripe retry logic

**Technical Notes:**
- Stripe automatically retries failed payments (Smart Retries)
- Implement grace period: keep premium features active for 7 days
- After grace period, downgrade to Free
- Email user with update payment link (Customer Portal)

**Files to Create/Modify:**
- `backend/app/services/billing_service.py` - Add `handle_payment_failed()`
- `backend/app/workers/billing_cleanup.py` - Daily job to expire grace periods

---

### TASK-P2-011: Plan Enforcement Middleware
**Category:** Billing  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-006

**Description:**
Create middleware to enforce plan limits (messages, agents, storage) on all API endpoints.

**Acceptance Criteria:**
- [ ] Check user plan before resource-intensive operations
- [ ] Enforce daily message limits (Free: 20, Starter: 200, Pro: unlimited)
- [ ] Enforce agent count limits (Free: 1, Starter: 5, Pro: 20, Team: 50)
- [ ] Enforce storage limits (Free: 100MB, Starter: 2GB, Pro: 10GB, Team: 50GB)
- [ ] Return 402 Payment Required when limit exceeded
- [ ] Include upgrade prompt in error response

**Technical Notes:**
- Use FastAPI dependency injection
- Cache plan limits in Redis for performance
- Check usage counters from `usage` table
- Return JSON: `{ "error": "Limit exceeded", "upgrade_url": "/pricing", "current_usage": 20, "limit": 20 }`

**Files to Create/Modify:**
- `backend/app/core/permissions.py` - Add `enforce_plan_limits()` dependency
- `backend/app/api/deps.py` - Plan limit checking functions

---

### TASK-P2-012: Usage Tracking Integration
**Category:** Billing  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-011

**Description:**
Integrate usage tracking into chat, file upload, and agent creation endpoints.

**Acceptance Criteria:**
- [ ] Increment message counter on each chat message
- [ ] Increment file_upload counter on successful upload
- [ ] Track storage usage in bytes
- [ ] Track token usage (input/output)
- [ ] Aggregate daily usage in `usage` table
- [ ] Reset daily counters at midnight UTC

**Technical Notes:**
- Use atomic updates: `UPDATE usage SET messages_sent = messages_sent + 1`
- Create usage record if not exists for today
- Background worker to aggregate and reset counters
- Store usage data for billing/analytics

**Files to Create/Modify:**
- `backend/app/services/usage_service.py`
- `backend/app/api/v1/chat.py` - Add usage tracking
- `backend/app/api/v1/files.py` - Add usage tracking

---

### TASK-P2-013: Billing Page UI - Current Plan Display
**Category:** Billing  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-006

**Description:**
Create billing page showing current plan, usage stats, and upgrade options.

**Acceptance Criteria:**
- [ ] Display current plan name and price
- [ ] Show next billing date
- [ ] Display usage meters (messages, storage, agents)
- [ ] Show percentage of limit used
- [ ] Highlight when approaching limits (>80%)
- [ ] "Manage Subscription" button (links to Customer Portal)

**Technical Notes:**
- Route: `/settings/billing`
- Use `UsageMeter` component from FRONTEND_SPEC
- Fetch current usage from `/api/usage/current`
- Show upgrade prompt if on Free plan

**UI Components:**
- `CurrentPlanCard` - Display plan details
- `UsageMeter` - Show usage vs. limit
- `UpgradePrompt` - CTA for higher plans

**Files to Create/Modify:**
- `frontend/app/(dashboard)/settings/billing/page.tsx`
- `frontend/components/billing/CurrentPlanCard.tsx`
- `frontend/components/billing/UsageMeter.tsx`

---

### TASK-P2-014: Billing Page UI - Upgrade Flow
**Category:** Billing  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-013

**Description:**
Create upgrade flow with plan comparison and Stripe Checkout integration.

**Acceptance Criteria:**
- [ ] "Upgrade" button on billing page
- [ ] Plan comparison modal/page
- [ ] Feature comparison table
- [ ] "Select Plan" buttons for each tier
- [ ] Redirect to Stripe Checkout on selection
- [ ] Handle success/cancel redirects
- [ ] Show success message after upgrade

**Technical Notes:**
- Call `POST /api/billing/create-checkout` with selected price_id
- Redirect to Stripe hosted checkout
- Success URL: `/billing/success?session_id={CHECKOUT_SESSION_ID}`
- Poll backend to check subscription activation
- Show confetti animation on success

**UI Components:**
- `PricingComparison` - Feature comparison table
- `PlanCard` - Individual plan card with CTA

**Files to Create/Modify:**
- `frontend/app/(dashboard)/settings/billing/page.tsx`
- `frontend/components/billing/UpgradeModal.tsx`
- `frontend/components/billing/PricingComparison.tsx`
- `frontend/app/billing/success/page.tsx` - Success page
- `frontend/app/billing/cancel/page.tsx` - Cancel page

---

### TASK-P2-015: Billing Page UI - Invoice History
**Category:** Billing  
**Type:** Frontend  
**Priority:** P2  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-013

**Description:**
Display list of past invoices with download links.

**Acceptance Criteria:**
- [ ] List all invoices from Stripe
- [ ] Show: date, amount, status, invoice PDF link
- [ ] Pagination support
- [ ] Download invoice as PDF
- [ ] Filter by status (paid, pending, failed)
- [ ] Sort by date

**Technical Notes:**
- Fetch from `/api/billing/invoices`
- Backend calls `stripe.Invoice.list(customer=...)`
- Link to Stripe hosted invoice page
- Show last 12 months by default

**API Endpoints:**
- `GET /api/billing/invoices` - List user's invoices

**UI Components:**
- `InvoiceList` - Table of invoices
- `InvoiceRow` - Single invoice row

**Files to Create/Modify:**
- `frontend/app/(dashboard)/settings/billing/page.tsx`
- `frontend/components/billing/InvoiceList.tsx`
- `backend/app/api/v1/billing.py` - Add invoice listing endpoint

---

### TASK-P2-016: Downgrade Flow
**Category:** Billing  
**Type:** Backend + Frontend  
**Priority:** P2  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-014

**Description:**
Implement downgrade flow allowing users to switch to lower-tier plans.

**Acceptance Criteria:**
- [ ] "Change Plan" option in billing page
- [ ] Show confirmation modal with impact (loss of features)
- [ ] Cancel subscription at period end (don't charge immediately)
- [ ] Send downgrade confirmation email
- [ ] Keep premium features until period end
- [ ] Show countdown to downgrade date

**Technical Notes:**
- Use `stripe.Subscription.modify(cancel_at_period_end=True)`
- Don't delete subscription, just schedule cancellation
- User can re-upgrade before period end
- Show warning: "You will lose access to X agents, X integrations"

**Files to Create/Modify:**
- `frontend/components/billing/DowngradeModal.tsx`
- `backend/app/api/v1/billing.py` - Add downgrade endpoint

---

### TASK-P2-017: Payment Failure Handling UI
**Category:** Billing  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-010

**Description:**
Display payment failure alerts and update payment method flow.

**Acceptance Criteria:**
- [ ] Banner on dashboard when payment fails
- [ ] "Update Payment Method" CTA
- [ ] Link to Customer Portal
- [ ] Show grace period countdown
- [ ] Dismiss banner after payment updated
- [ ] Email notification sent

**Technical Notes:**
- Check `user.payment_failed` flag (set by webhook)
- Show banner: "Payment failed. Update your payment method to keep premium features."
- Grace period: 7 days

**UI Components:**
- `PaymentFailureBanner` - Alert banner

**Files to Create/Modify:**
- `frontend/components/billing/PaymentFailureBanner.tsx`
- `frontend/app/(dashboard)/layout.tsx` - Add banner to layout

---

### TASK-P2-018: Billing Analytics Dashboard (Internal)
**Category:** Billing  
**Type:** Backend  
**Priority:** P3  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-009

**Description:**
Create internal admin dashboard to view billing metrics and revenue.

**Acceptance Criteria:**
- [ ] Total MRR (Monthly Recurring Revenue)
- [ ] Active subscriptions by plan
- [ ] Churn rate
- [ ] Failed payments count
- [ ] New signups vs. upgrades
- [ ] Revenue charts (last 90 days)

**Technical Notes:**
- Admin-only endpoint: `GET /api/admin/billing/metrics`
- Aggregate data from Stripe and database
- Use Stripe reporting API for revenue data
- Cache metrics for 1 hour

**API Endpoints:**
- `GET /api/admin/billing/metrics`

**Files to Create/Modify:**
- `backend/app/api/v1/admin.py`
- `backend/app/services/analytics_service.py`

---

## 2. Agent Builder UI (19 Tasks)

### TASK-P2-019: Agent Database Schema Extension
**Category:** Agent Builder  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 2 hours  
**Dependencies:** None

**Description:**
Extend agent database schema to support custom configurations, folder access, and tool settings.

**Acceptance Criteria:**
- [ ] Add columns to `agents` table: description, color, custom_instructions
- [ ] Ensure `agent_folders` junction table exists
- [ ] Ensure `agent_tools` junction table exists
- [ ] Ensure `agent_integrations` junction table exists
- [ ] Create migration script
- [ ] Add indexes for performance

**Technical Notes:**
- Use Alembic for migrations
- Add JSONB column for future extensibility: `advanced_config`
- Foreign key constraints for referential integrity

**Files to Create/Modify:**
- `backend/alembic/versions/002_agent_schema_extension.py`
- `backend/app/models/agent.py`

---

### TASK-P2-020: Agent Builder Page Layout
**Category:** Agent Builder  
**Type:** Frontend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-019

**Description:**
Create multi-section agent builder page with navigation and save/cancel actions.

**Acceptance Criteria:**
- [ ] Route: `/agents/new`
- [ ] Stepper UI with sections: Info, Prompt, Knowledge, Tools, Integrations, Review
- [ ] Progress indicator showing current section
- [ ] "Save" button (fixed footer)
- [ ] "Cancel" button
- [ ] Unsaved changes warning
- [ ] Mobile responsive layout

**Technical Notes:**
- Use shadcn/ui Tabs or custom Stepper
- Store form state in Zustand or React state
- Validate each section before allowing next
- Show loader while saving

**UI Components:**
- `AgentBuilder` - Main form container
- `BuilderStepper` - Progress steps
- `BuilderFooter` - Save/Cancel buttons

**Files to Create/Modify:**
- `frontend/app/(dashboard)/agents/new/page.tsx`
- `frontend/components/agents/AgentBuilder.tsx`
- `frontend/components/agents/BuilderStepper.tsx`

---

### TASK-P2-021: Basic Info Form Section
**Category:** Agent Builder  
**Type:** Frontend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-020

**Description:**
Create form section for agent name, avatar, and description.

**Acceptance Criteria:**
- [ ] Name input (required, max 100 chars)
- [ ] Avatar picker (emoji or upload image)
- [ ] Description textarea (optional, max 500 chars)
- [ ] Color picker for agent theme
- [ ] Real-time validation
- [ ] Character counters

**Technical Notes:**
- Use `emoji-picker-react` for emoji selection
- Image upload to S3 for custom avatars (future)
- Validate name uniqueness within workspace
- Default avatar: 🤖

**UI Components:**
- `AvatarPicker` - Emoji/image selector
- `ColorPicker` - Theme color selector

**Files to Create/Modify:**
- `frontend/components/agents/BasicInfoForm.tsx`
- `frontend/components/agents/AvatarPicker.tsx`
- `frontend/components/agents/ColorPicker.tsx`

---

### TASK-P2-022: System Prompt Editor with Examples
**Category:** Agent Builder  
**Type:** Frontend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-021

**Description:**
Create rich text editor for system prompt with examples, templates, and live preview.

**Acceptance Criteria:**
- [ ] Large textarea with syntax highlighting (optional)
- [ ] Character counter (max 10,000)
- [ ] Template dropdown with pre-built prompts
- [ ] Example prompts sidebar
- [ ] Live preview of formatted prompt
- [ ] Tips/best practices section
- [ ] Warning for prompt injection attempts

**Technical Notes:**
- Use plain textarea or Monaco Editor for advanced users
- Templates: "Finance Assistant", "Content Writer", "Code Helper", "Customer Support"
- Highlight variables: {{user_name}}, {{date}}, etc.
- Validate for dangerous keywords (logged, not blocked)

**UI Components:**
- `PromptEditor` - Main editor
- `PromptTemplates` - Template selector
- `PromptPreview` - Preview panel

**Files to Create/Modify:**
- `frontend/components/agents/PromptEditor.tsx`
- `frontend/components/agents/PromptTemplates.tsx`
- `frontend/lib/prompt-templates.ts` - Template definitions

---

### TASK-P2-023: Folder Access Selector (Tree Checkbox)
**Category:** Agent Builder  
**Type:** Frontend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-022

**Description:**
Create hierarchical folder tree with checkboxes to select which folders the agent can access.

**Acceptance Criteria:**
- [ ] Tree view of all folders in workspace
- [ ] Checkboxes for selection
- [ ] Select all / Deselect all buttons
- [ ] Parent checkbox selects all children
- [ ] Show file count per folder
- [ ] Expand/collapse folders
- [ ] Search filter

**Technical Notes:**
- Use recursive component for tree rendering
- Store selected folder IDs in array
- Fetch folders from `/api/workspaces/:id/folders`
- If no folders selected, agent has access to all

**UI Components:**
- `FolderTree` - Recursive tree component
- `FolderTreeItem` - Single folder node

**Files to Create/Modify:**
- `frontend/components/agents/FolderSelector.tsx`
- `frontend/components/agents/FolderTree.tsx`

---

### TASK-P2-024: Tool Configuration Panel
**Category:** Agent Builder  
**Type:** Frontend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-023

**Description:**
Create UI to enable/disable tools and configure tool-specific settings.

**Acceptance Criteria:**
- [ ] Grid of available tools
- [ ] Toggle switch for each tool
- [ ] Tool name, icon, description
- [ ] "Pro" badge for premium tools
- [ ] Tool-specific config modal (if needed)
- [ ] Group tools by category
- [ ] Select recommended tools by default

**Technical Notes:**
- Fetch available tools from `/api/tools`
- Categories: Data, Analysis, Integration, Web, System
- Premium tools: database_query, ssh_execute, custom_api
- Store enabled tool IDs and config

**API Endpoints:**
- `GET /api/tools` - List all available tools with metadata

**UI Components:**
- `ToolSelector` - Grid of tools
- `ToolCard` - Individual tool with toggle
- `ToolConfigModal` - Tool-specific settings

**Files to Create/Modify:**
- `frontend/components/agents/ToolSelector.tsx`
- `frontend/components/agents/ToolCard.tsx`
- `frontend/components/agents/ToolConfigModal.tsx`

---

### TASK-P2-025: Integration Selector
**Category:** Agent Builder  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-024

**Description:**
Create UI to select which user integrations the agent can use.

**Acceptance Criteria:**
- [ ] List user's connected integrations
- [ ] Checkboxes to select integrations
- [ ] Show integration type and status
- [ ] "Connect New Integration" button
- [ ] Warning if integration is disconnected
- [ ] Permission scope selector (read/write)

**Technical Notes:**
- Fetch from `/api/integrations`
- Only show active integrations
- Link to `/integrations/new` for adding more
- Store selected integration IDs

**UI Components:**
- `IntegrationSelector` - List with checkboxes
- `IntegrationCard` - Integration display

**Files to Create/Modify:**
- `frontend/components/agents/IntegrationSelector.tsx`

---

### TASK-P2-026: Language Preference Selector
**Category:** Agent Builder  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-025

**Description:**
Add language preference dropdown for agent responses.

**Acceptance Criteria:**
- [ ] Dropdown with languages: English, Hindi, Auto-detect
- [ ] Explanation text
- [ ] Preview system prompt modification
- [ ] Default: English

**Technical Notes:**
- Append to system prompt: "Respond in {language}"
- Auto-detect uses user's browser language

**Files to Create/Modify:**
- `frontend/components/agents/LanguageSelector.tsx`

---

### TASK-P2-027: Agent Preview & Test Panel
**Category:** Agent Builder  
**Type:** Frontend  
**Priority:** P2  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-026

**Description:**
Create preview panel showing agent configuration and test chat interface.

**Acceptance Criteria:**
- [ ] Summary card with all settings
- [ ] Test chat window (mini version)
- [ ] Send test message to agent
- [ ] See RAG sources used
- [ ] See tools executed
- [ ] "Try It" button

**Technical Notes:**
- Use same ChatContainer component
- Create temporary agent session for testing
- Limit test messages to 5 per session
- Show preview: "This agent has access to 3 folders, 5 tools"

**UI Components:**
- `AgentPreview` - Summary card
- `TestChatPanel` - Mini chat interface

**Files to Create/Modify:**
- `frontend/components/agents/AgentPreview.tsx`
- `frontend/components/agents/TestChatPanel.tsx`

---

### TASK-P2-028: Agent Save & Validation
**Category:** Agent Builder  
**Type:** Frontend + Backend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-027

**Description:**
Implement save functionality with validation and error handling.

**Acceptance Criteria:**
- [ ] Validate all required fields
- [ ] Show validation errors inline
- [ ] Disable save button if invalid
- [ ] Call `POST /api/agents` with config
- [ ] Handle success: redirect to agent page
- [ ] Handle errors: show error message
- [ ] Show loading state while saving
- [ ] Success toast notification

**Technical Notes:**
- Validate: name (required), at least 1 folder or "all"
- Backend validates ownership of folders/integrations
- Return agent ID on success
- Redirect to `/agents/:id`

**Files to Create/Modify:**
- `frontend/components/agents/AgentBuilder.tsx` - Add save logic
- `frontend/lib/api/agents.ts` - API client
- `backend/app/api/v1/agents.py` - Extend create endpoint

---

### TASK-P2-029: Agent CRUD API - Extended
**Category:** Agent Builder  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-019

**Description:**
Extend agent API to support full custom configuration (folders, tools, integrations).

**Acceptance Criteria:**
- [ ] `POST /api/agents` accepts full config (name, prompt, folders, tools, integrations)
- [ ] `PATCH /api/agents/:id` updates all fields
- [ ] Validate user owns workspace
- [ ] Validate folder IDs belong to workspace
- [ ] Validate integration IDs belong to user
- [ ] Create junction table records
- [ ] Return full agent with associations

**Technical Notes:**
- Use Pydantic schema for validation
- Atomic transaction for multi-table inserts
- Check plan limits (max agents per plan)

**API Endpoints:**
- `POST /api/agents`
  - Request: `AgentCreate` schema
  - Response: `AgentResponse` with full config
- `PATCH /api/agents/:id`
  - Request: `AgentUpdate` schema
  - Response: Updated `AgentResponse`

**Files to Create/Modify:**
- `backend/app/api/v1/agents.py`
- `backend/app/schemas/agent.py`
- `backend/app/services/agent_service.py`

---

### TASK-P2-030: Edit Existing Agent
**Category:** Agent Builder  
**Type:** Frontend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-029

**Description:**
Create edit flow for existing agents (pre-fill form with current config).

**Acceptance Criteria:**
- [ ] Route: `/agents/:id/edit`
- [ ] Fetch agent data from API
- [ ] Pre-fill all form fields
- [ ] Same UI as create
- [ ] Update agent on save
- [ ] Show "Saved" confirmation
- [ ] Redirect back to agent page

**Technical Notes:**
- Fetch from `GET /api/agents/:id`
- Use same AgentBuilder component
- Pass agent prop to pre-fill
- Call `PATCH /api/agents/:id` on save

**Files to Create/Modify:**
- `frontend/app/(dashboard)/agents/[id]/edit/page.tsx`

---

### TASK-P2-031: Clone Agent Flow
**Category:** Agent Builder  
**Type:** Frontend + Backend  
**Priority:** P2  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-030

**Description:**
Allow users to clone an existing agent to create a copy.

**Acceptance Criteria:**
- [ ] "Clone" button on agent page
- [ ] Clone API endpoint duplicates agent
- [ ] New name: "Copy of {original name}"
- [ ] Copy all settings (prompt, folders, tools)
- [ ] Redirect to edit page for new agent
- [ ] Toast: "Agent cloned successfully"

**Technical Notes:**
- Backend: `POST /api/agents/:id/clone`
- Create new agent with same config
- User can modify after cloning

**API Endpoints:**
- `POST /api/agents/:id/clone`
  - Response: New agent ID

**Files to Create/Modify:**
- `frontend/app/(dashboard)/agents/[id]/page.tsx` - Add clone button
- `backend/app/api/v1/agents.py` - Add clone endpoint
- `backend/app/services/agent_service.py` - Add clone logic

---

### TASK-P2-032: Delete Agent with Confirmation
**Category:** Agent Builder  
**Type:** Frontend + Backend  
**Priority:** P1  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-029

**Description:**
Implement agent deletion with confirmation dialog.

**Acceptance Criteria:**
- [ ] "Delete" button on agent page (danger zone)
- [ ] Confirmation modal: "Type agent name to confirm"
- [ ] Delete agent and all associations
- [ ] Delete associated chat sessions (optional: archive)
- [ ] Show success toast
- [ ] Redirect to agents list

**Technical Notes:**
- Use DELETE endpoint: `DELETE /api/agents/:id`
- Cascade delete junction table records
- Keep chat history or delete (user preference?)

**Files to Create/Modify:**
- `frontend/components/agents/DeleteAgentModal.tsx`
- `backend/app/api/v1/agents.py` - DELETE endpoint

---

### TASK-P2-033: Agent Dashboard (My Agents)
**Category:** Agent Builder  
**Type:** Frontend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-029

**Description:**
Create main agents page showing all user-created agents.

**Acceptance Criteria:**
- [ ] Route: `/agents`
- [ ] Grid of agent cards
- [ ] Show: name, avatar, description, last used
- [ ] "Create New Agent" button
- [ ] Filter: My Agents / Templates / Public
- [ ] Search bar
- [ ] Sort: Recent, Name, Most Used
- [ ] Empty state if no agents

**Technical Notes:**
- Fetch from `GET /api/agents`
- Use AgentCard component
- Click card to open agent detail page

**UI Components:**
- `AgentGrid` - Grid layout
- `AgentCard` - Preview card

**Files to Create/Modify:**
- `frontend/app/(dashboard)/agents/page.tsx`
- `frontend/components/agents/AgentGrid.tsx`
- `frontend/components/agents/AgentCard.tsx`

---

### TASK-P2-034: Agent Detail Page
**Category:** Agent Builder  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-033

**Description:**
Create detailed agent view with tabs for overview, settings, chat, and analytics.

**Acceptance Criteria:**
- [ ] Route: `/agents/:id`
- [ ] Agent header (name, avatar, description)
- [ ] Tabs: Overview, Edit, Chat, Analytics
- [ ] Overview: Show folders, tools, integrations, stats
- [ ] Quick action buttons: Chat, Edit, Clone, Delete
- [ ] Mobile responsive

**Technical Notes:**
- Fetch from `GET /api/agents/:id`
- Use shadcn/ui Tabs
- Show usage stats: total messages, last used, avg response time

**UI Components:**
- `AgentHeader` - Name, avatar, actions
- `AgentOverview` - Configuration summary
- `AgentStats` - Usage statistics

**Files to Create/Modify:**
- `frontend/app/(dashboard)/agents/[id]/page.tsx`
- `frontend/components/agents/AgentHeader.tsx`
- `frontend/components/agents/AgentOverview.tsx`
- `frontend/components/agents/AgentStats.tsx`

---

### TASK-P2-035: Agent Chat Interface
**Category:** Agent Builder  
**Type:** Frontend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-034

**Description:**
Create dedicated chat interface for specific agent with context.

**Acceptance Criteria:**
- [ ] Route: `/agents/:id/chat`
- [ ] Use existing ChatContainer component
- [ ] Show agent info in header
- [ ] Display RAG sources used
- [ ] Show tool executions
- [ ] Auto-create chat session for agent
- [ ] Save chat history

**Technical Notes:**
- Reuse ChatContainer from general chat
- Pass agentId to load agent context
- Show which folders/tools are active
- Highlight when RAG is used

**Files to Create/Modify:**
- `frontend/app/(dashboard)/agents/[id]/chat/page.tsx`

---

### TASK-P2-036: Template-Based Agent Creation
**Category:** Agent Builder  
**Type:** Backend + Frontend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-029

**Description:**
Allow users to create agents from pre-built templates.

**Acceptance Criteria:**
- [ ] Backend: Define agent templates in code/DB
- [ ] Frontend: Template gallery page
- [ ] "Use Template" button
- [ ] Pre-fill agent builder with template config
- [ ] User can modify before saving
- [ ] Track which template was used

**Technical Notes:**
- Templates: PDF Analyzer, Hindi Assistant, Data Analyst, Calendar Assistant
- Backend: `GET /api/agents/templates`
- Frontend: Show templates in grid, click to create

**API Endpoints:**
- `GET /api/agents/templates` - List templates
- `POST /api/agents/from-template/:templateId` - Create from template

**Files to Create/Modify:**
- `frontend/app/(dashboard)/agents/templates/page.tsx`
- `backend/app/services/agent_service.py` - Add templates
- `backend/app/templates/agents.json` - Template definitions

---

### TASK-P2-037: Agent Permissions UI (Future: Team)
**Category:** Agent Builder  
**Type:** Frontend  
**Priority:** P3  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-034

**Description:**
Add UI for agent sharing permissions (Team plan feature, prepare for Phase 3).

**Acceptance Criteria:**
- [ ] "Share" section in agent settings
- [ ] Toggle: Private / Team / Public
- [ ] Member selector (Team plan)
- [ ] Permission levels: View, Use, Edit
- [ ] Show who has access
- [ ] Disabled for Free/Starter plans

**Technical Notes:**
- UI only for now, backend in Phase 3
- Show upgrade prompt for Free/Starter

**Files to Create/Modify:**
- `frontend/components/agents/AgentPermissions.tsx`

---

## 3. Google Calendar Integration (14 Tasks)

### TASK-P2-038: Google Cloud Project Setup
**Category:** Google Integration  
**Type:** Infra  
**Priority:** P0  
**Estimate:** 2 hours  
**Dependencies:** None

**Description:**
Create Google Cloud Project and configure OAuth consent screen for Calendar API.

**Acceptance Criteria:**
- [ ] Google Cloud Project created: "AgentForge"
- [ ] OAuth consent screen configured (external)
- [ ] App name, logo, privacy policy URL set
- [ ] Support email configured
- [ ] Scopes requested: calendar.readonly, calendar.events
- [ ] Authorized domains added: agentforge.com

**Technical Notes:**
- Use Google Cloud Console
- Enable Google Calendar API
- Add test users for development
- Submit for verification (for production)

**Files to Create/Modify:**
- `docs/google-oauth-setup.md`

---

### TASK-P2-039: OAuth 2.0 Credentials Creation
**Category:** Google Integration  
**Type:** Infra  
**Priority:** P0  
**Estimate:** 1 hour  
**Dependencies:** TASK-P2-038

**Description:**
Create OAuth 2.0 credentials (Client ID and Secret) for web application.

**Acceptance Criteria:**
- [ ] OAuth 2.0 Client ID created
- [ ] Client Secret generated
- [ ] Authorized redirect URIs configured:
  - `http://localhost:3000/api/integrations/google/callback` (dev)
  - `https://agentforge.com/api/integrations/google/callback` (prod)
- [ ] Credentials stored in AWS Secrets Manager
- [ ] Environment variables configured

**Technical Notes:**
- Download credentials JSON
- Store in Secrets Manager: GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET

**Files to Create/Modify:**
- `.env.example` - Add GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET
- `backend/app/core/config.py` - Load from env

---

### TASK-P2-040: OAuth Flow Backend - Authorization URL
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-039

**Description:**
Create endpoint to initiate OAuth flow by generating Google authorization URL.

**Acceptance Criteria:**
- [ ] Endpoint: `GET /api/integrations/google/auth`
- [ ] Generate authorization URL with correct scopes
- [ ] Include state parameter for CSRF protection
- [ ] Return authorization URL to frontend
- [ ] Store state in session/cache for verification

**Technical Notes:**
- Use `google-auth-oauthlib` library
- Scopes: `https://www.googleapis.com/auth/calendar.readonly`, `https://www.googleapis.com/auth/calendar.events`
- Store state in Redis with 10min TTL
- Redirect URI: `/api/integrations/google/callback`

**API Endpoints:**
- `GET /api/integrations/google/auth`
  - Response: `{ "authorization_url": "https://accounts.google.com/o/oauth2/v2/auth?..." }`

**Files to Create/Modify:**
- `backend/app/api/v1/integrations.py`
- `backend/app/integrations/oauth/google_calendar.py`
- `backend/app/integrations/oauth/oauth_handler.py`

---

### TASK-P2-041: OAuth Flow Backend - Callback Handler
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-040

**Description:**
Create callback endpoint to exchange authorization code for access/refresh tokens.

**Acceptance Criteria:**
- [ ] Endpoint: `GET /api/integrations/google/callback`
- [ ] Verify state parameter (CSRF protection)
- [ ] Exchange code for tokens
- [ ] Store tokens encrypted in database
- [ ] Create Integration record
- [ ] Redirect to frontend success page
- [ ] Handle errors gracefully

**Technical Notes:**
- Validate state matches stored value
- Exchange code using `flow.fetch_token(code=...)`
- Encrypt tokens before storing
- Store: access_token, refresh_token, token_expiry
- Set integration status to 'active'

**API Endpoints:**
- `GET /api/integrations/google/callback?code=...&state=...`
  - Success: Redirect to `/integrations?success=google_calendar`
  - Error: Redirect to `/integrations?error=...`

**Files to Create/Modify:**
- `backend/app/api/v1/integrations.py`
- `backend/app/integrations/oauth/google_calendar.py`
- `backend/app/models/integration.py`

---

### TASK-P2-042: Token Storage & Encryption
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-041

**Description:**
Implement secure token storage with encryption for OAuth credentials.

**Acceptance Criteria:**
- [ ] Encrypt access_token and refresh_token using AES-256
- [ ] Store encrypted tokens in `integrations.config` JSONB column
- [ ] Decrypt tokens when needed for API calls
- [ ] Use application-level encryption key from AWS Secrets Manager
- [ ] Never log decrypted tokens

**Technical Notes:**
- Use `cryptography` library: Fernet symmetric encryption
- Encryption key stored in AWS Secrets Manager
- Format: `{ "access_token": "encrypted_...", "refresh_token": "encrypted_...", "token_expiry": "2026-..." }`

**Files to Create/Modify:**
- `backend/app/utils/encryption.py`
- `backend/app/integrations/oauth/google_calendar.py`

---

### TASK-P2-043: Token Refresh Logic
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-042

**Description:**
Implement automatic token refresh when access token expires.

**Acceptance Criteria:**
- [ ] Detect expired access token (check expiry datetime)
- [ ] Use refresh token to get new access token
- [ ] Update stored tokens in database
- [ ] Retry original API call with new token
- [ ] Handle refresh token expiration (revoke integration)
- [ ] Log token refresh events

**Technical Notes:**
- Check token_expiry before each API call
- Refresh if expires in < 5 minutes
- Use `google.auth.transport.requests.Request().refresh(credentials)`
- If refresh fails, set integration status to 'error' and notify user

**Files to Create/Modify:**
- `backend/app/integrations/oauth/google_calendar.py` - Add refresh logic
- `backend/app/services/integration_service.py`

---

### TASK-P2-044: Google Calendar API Client
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-043

**Description:**
Create Google Calendar API client wrapper for common operations.

**Acceptance Criteria:**
- [ ] Initialize Calendar API client with credentials
- [ ] Method: list_calendars()
- [ ] Method: list_events(calendar_id, start, end)
- [ ] Method: create_event(calendar_id, event_data)
- [ ] Method: update_event(event_id, updates)
- [ ] Method: delete_event(event_id)
- [ ] Handle API errors and rate limits

**Technical Notes:**
- Use `google-api-python-client`
- Build service: `build('calendar', 'v3', credentials=creds)`
- Implement retry logic for rate limits (exponential backoff)
- Return standardized event format

**Files to Create/Modify:**
- `backend/app/integrations/oauth/google_calendar.py`
- `backend/app/integrations/oauth/calendar_client.py`

---

### TASK-P2-045: Calendar List Tool
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-044

**Description:**
Create tool for agents to list user's Google Calendars.

**Acceptance Criteria:**
- [ ] Tool: `gcal_list_calendars`
- [ ] Returns: list of calendar names and IDs
- [ ] Filter: primary calendar, owned calendars
- [ ] Error handling

**Technical Notes:**
- Call `service.calendarList().list().execute()`
- Return: `[{ "id": "primary", "name": "My Calendar", "primary": true }, ...]`

**Files to Create/Modify:**
- `backend/app/tools/integration/gcal_tools.py`
- `backend/app/tools/registry.py` - Register tool

---

### TASK-P2-046: Calendar Events List Tool
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-045

**Description:**
Create tool to list calendar events within a date range.

**Acceptance Criteria:**
- [ ] Tool: `gcal_list_events`
- [ ] Parameters: start_date, end_date, calendar_id (optional)
- [ ] Returns: list of events with title, start, end, location, attendees
- [ ] Default: next 7 days
- [ ] Pagination support

**Technical Notes:**
- Call `service.events().list(calendarId, timeMin, timeMax).execute()`
- Parse datetime strings (ISO 8601)
- Default calendar: 'primary'
- Max results: 50 events

**Files to Create/Modify:**
- `backend/app/tools/integration/gcal_tools.py`

---

### TASK-P2-047: Create Event Tool
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-046

**Description:**
Create tool to create new calendar events.

**Acceptance Criteria:**
- [ ] Tool: `gcal_create_event`
- [ ] Parameters: title, start_datetime, end_datetime, description, location, attendees
- [ ] Returns: event ID and link
- [ ] Validate datetime formats
- [ ] Handle timezone (user's timezone)
- [ ] Send notifications to attendees (optional parameter)

**Technical Notes:**
- Call `service.events().insert(calendarId, body=event).execute()`
- Event format: `{ "summary": "...", "start": {"dateTime": "...", "timeZone": "..."}, "end": {...}, "attendees": [...] }`
- Return event link: `event['htmlLink']`

**Files to Create/Modify:**
- `backend/app/tools/integration/gcal_tools.py`

---

### TASK-P2-048: Update/Delete Event Tools
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P2  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-047

**Description:**
Create tools to update or delete existing calendar events.

**Acceptance Criteria:**
- [ ] Tool: `gcal_update_event`
- [ ] Tool: `gcal_delete_event`
- [ ] Update: modify title, time, description
- [ ] Delete: remove event completely
- [ ] Verify event ownership before modifying

**Technical Notes:**
- Update: `service.events().patch(calendarId, eventId, body=updates).execute()`
- Delete: `service.events().delete(calendarId, eventId).execute()`

**Files to Create/Modify:**
- `backend/app/tools/integration/gcal_tools.py`

---

### TASK-P2-049: OAuth Flow Frontend
**Category:** Google Integration  
**Type:** Frontend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-041

**Description:**
Create frontend UI to initiate Google Calendar OAuth connection.

**Acceptance Criteria:**
- [ ] "Connect Google Calendar" button on integrations page
- [ ] Click opens OAuth popup or redirects
- [ ] Handle OAuth callback
- [ ] Show loading state during connection
- [ ] Display success/error messages
- [ ] Show connected account info after success

**Technical Notes:**
- Call `/api/integrations/google/auth` to get authorization URL
- Open in popup: `window.open(authUrl, 'Google OAuth', 'width=600,height=700')`
- Listen for callback message from popup
- Refresh integrations list on success

**UI Components:**
- `GoogleCalendarConnectButton`
- `OAuthPopup`

**Files to Create/Modify:**
- `frontend/app/(dashboard)/integrations/page.tsx`
- `frontend/components/integrations/GoogleCalendarConnect.tsx`
- `frontend/lib/oauth-popup.ts`

---

### TASK-P2-050: Integration Settings UI
**Category:** Google Integration  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-049

**Description:**
Create UI to manage connected Google Calendar integration.

**Acceptance Criteria:**
- [ ] Show connected account email
- [ ] Show connection status (active/error)
- [ ] "Test Connection" button
- [ ] "Disconnect" button with confirmation
- [ ] List calendars accessible
- [ ] Last synced timestamp

**Technical Notes:**
- Fetch from `/api/integrations/:id`
- Test connection: `POST /api/integrations/:id/test`
- Disconnect: `DELETE /api/integrations/:id`

**UI Components:**
- `IntegrationDetailCard`
- `ConnectionStatus`

**Files to Create/Modify:**
- `frontend/app/(dashboard)/integrations/[id]/page.tsx`
- `frontend/components/integrations/IntegrationDetailCard.tsx`

---

### TASK-P2-051: Calendar Agent Template
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-048

**Description:**
Create pre-built "Calendar Assistant" agent template with Google Calendar tools.

**Acceptance Criteria:**
- [ ] Template name: "Calendar Assistant"
- [ ] Avatar: 📅
- [ ] System prompt optimized for calendar tasks
- [ ] Pre-enabled tools: gcal_list_events, gcal_create_event, gcal_update_event
- [ ] Example prompts included

**Technical Notes:**
- System prompt: "You are a helpful calendar assistant. Help users manage their schedule, create events, and check availability."
- Requires Google Calendar integration to be connected

**Files to Create/Modify:**
- `backend/app/templates/agents.json`

---

## 4. Google Drive Integration (13 Tasks)

### TASK-P2-052: Google Drive OAuth Scopes Configuration
**Category:** Google Integration  
**Type:** Infra  
**Priority:** P0  
**Estimate:** 1 hour  
**Dependencies:** TASK-P2-039

**Description:**
Add Google Drive scopes to OAuth consent screen and credentials.

**Acceptance Criteria:**
- [ ] Scopes added: drive.readonly, drive.file
- [ ] OAuth consent screen updated
- [ ] Test with Google's OAuth Playground
- [ ] Document scopes in code

**Technical Notes:**
- drive.readonly: Read all Drive files
- drive.file: Read/write files created by the app
- Same OAuth credentials as Calendar

**Files to Create/Modify:**
- `docs/google-oauth-setup.md`

---

### TASK-P2-053: Google Drive API Client
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-052

**Description:**
Create Google Drive API client wrapper for file operations.

**Acceptance Criteria:**
- [ ] Initialize Drive API client with credentials
- [ ] Method: list_files(folder_id, query)
- [ ] Method: get_file_metadata(file_id)
- [ ] Method: download_file(file_id)
- [ ] Method: upload_file(name, content, parent_folder)
- [ ] Handle API errors and rate limits

**Technical Notes:**
- Use `google-api-python-client`
- Build service: `build('drive', 'v3', credentials=creds)`
- Implement exponential backoff for rate limits

**Files to Create/Modify:**
- `backend/app/integrations/oauth/google_drive.py`
- `backend/app/integrations/oauth/drive_client.py`

---

### TASK-P2-054: Drive File Picker Integration
**Category:** Google Integration  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-053

**Description:**
Integrate Google Drive Picker API to allow users to select Drive files.

**Acceptance Criteria:**
- [ ] "Import from Google Drive" button
- [ ] Open Google Drive Picker modal
- [ ] User selects files
- [ ] Return file IDs to backend
- [ ] Import selected files to workspace

**Technical Notes:**
- Use Google Picker API: `google.picker.PickerBuilder()`
- Filter: documents, spreadsheets, PDFs
- On selection, call backend to sync files

**Files to Create/Modify:**
- `frontend/components/files/GoogleDrivePicker.tsx`
- `frontend/lib/google-picker.ts`

---

### TASK-P2-055: File Sync to Workspace
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-053

**Description:**
Sync selected Google Drive files to user's workspace.

**Acceptance Criteria:**
- [ ] Endpoint: `POST /api/integrations/google-drive/sync`
- [ ] Download file from Google Drive
- [ ] Upload to S3
- [ ] Create File record in database
- [ ] Trigger vectorization
- [ ] Return sync status

**Technical Notes:**
- Download file content using Drive API
- Store in S3 with metadata: `google_drive_file_id`
- Link file to folder in workspace
- Enable auto-sync (future): detect changes in Drive

**API Endpoints:**
- `POST /api/integrations/google-drive/sync`
  - Request: `{ "file_ids": ["..."], "folder_id": "..." }`
  - Response: `{ "synced_files": [...], "failed": [...] }`

**Files to Create/Modify:**
- `backend/app/api/v1/integrations.py`
- `backend/app/services/google_drive_service.py`

---

### TASK-P2-056: Folder Sync
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P2  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-055

**Description:**
Sync entire Google Drive folders to workspace.

**Acceptance Criteria:**
- [ ] Endpoint: `POST /api/integrations/google-drive/sync-folder`
- [ ] List all files in Drive folder
- [ ] Download and sync each file
- [ ] Create matching folder structure in workspace
- [ ] Progress tracking
- [ ] Handle large folders (paginate)

**Technical Notes:**
- Use Drive API to list folder contents
- Recursive sync for nested folders
- Limit: max 100 files per folder sync
- Background job for large syncs

**API Endpoints:**
- `POST /api/integrations/google-drive/sync-folder`
  - Request: `{ "drive_folder_id": "...", "workspace_folder_id": "..." }`
  - Response: `{ "status": "syncing", "job_id": "..." }`

**Files to Create/Modify:**
- `backend/app/services/google_drive_service.py`
- `backend/app/workers/drive_sync.py`

---

### TASK-P2-057: Auto-Refresh on Changes (Webhook)
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P3  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-056

**Description:**
Set up Google Drive webhooks to auto-sync when files change.

**Acceptance Criteria:**
- [ ] Register webhook with Google Drive API
- [ ] Endpoint: `POST /api/integrations/google-drive/webhook`
- [ ] Verify webhook signatures
- [ ] Detect file changes (create, update, delete)
- [ ] Re-sync changed files automatically
- [ ] Renew webhook subscriptions (expire after 24h)

**Technical Notes:**
- Use Drive API: `files.watch()` to register webhook
- Webhook notifications sent to public endpoint
- Need to renew subscriptions daily
- Store watch IDs in database

**Files to Create/Modify:**
- `backend/app/api/v1/integrations.py`
- `backend/app/workers/drive_webhook_renew.py`

---

### TASK-P2-058: Drive Browser UI
**Category:** Google Integration  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-054

**Description:**
Create UI to browse Google Drive files and folders.

**Acceptance Criteria:**
- [ ] List Drive files and folders
- [ ] Folder navigation (breadcrumbs)
- [ ] File icons by type
- [ ] "Sync to Workspace" button per file/folder
- [ ] Bulk selection
- [ ] Search Drive files

**Technical Notes:**
- Call backend to list files: `GET /api/integrations/google-drive/browse?folder_id=...`
- Show file metadata: name, size, modified date, owner
- Sync button triggers file import

**UI Components:**
- `DriveBrowser`
- `DriveFileCard`

**Files to Create/Modify:**
- `frontend/app/(dashboard)/integrations/google-drive/page.tsx`
- `frontend/components/integrations/DriveBrowser.tsx`

---

### TASK-P2-059: Sync Status Display
**Category:** Google Integration  
**Type:** Frontend  
**Priority:** P2  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-058

**Description:**
Show sync status for Google Drive files in workspace.

**Acceptance Criteria:**
- [ ] Badge on files: "Synced from Google Drive"
- [ ] Last synced timestamp
- [ ] "Re-sync" button
- [ ] Auto-sync toggle
- [ ] Sync progress indicator for large files

**Technical Notes:**
- Add `google_drive_file_id` to File model
- Show Drive icon badge on synced files
- Re-sync updates file content in S3 and re-vectorizes

**Files to Create/Modify:**
- `frontend/components/files/FileCard.tsx` - Add sync badge
- `backend/app/models/file.py` - Add google_drive_file_id column

---

### TASK-P2-060: Selective Sync Settings
**Category:** Google Integration  
**Type:** Frontend + Backend  
**Priority:** P3  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-059

**Description:**
Allow users to configure which Drive folders to auto-sync.

**Acceptance Criteria:**
- [ ] Settings page: `/integrations/google-drive/settings`
- [ ] List of selected folders for auto-sync
- [ ] Add/remove folders from sync list
- [ ] Sync frequency setting (manual, hourly, daily)
- [ ] Save preferences

**Technical Notes:**
- Store sync preferences in integration config
- Background job checks for changes based on frequency

**Files to Create/Modify:**
- `frontend/app/(dashboard)/integrations/google-drive/settings/page.tsx`
- `backend/app/models/integration.py` - Add sync_config JSONB

---

### TASK-P2-061: Drive File Search Tool (for Agents)
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P2  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-053

**Description:**
Create tool for agents to search Google Drive files.

**Acceptance Criteria:**
- [ ] Tool: `gdrive_search`
- [ ] Parameters: query, file_type
- [ ] Returns: list of matching files
- [ ] Agent can then sync/download files

**Technical Notes:**
- Use Drive API: `files.list(q='name contains "..."')`
- Return file metadata only (not content)

**Files to Create/Modify:**
- `backend/app/tools/integration/gdrive_tools.py`
- `backend/app/tools/registry.py`

---

### TASK-P2-062: Drive File Download Tool (for Agents)
**Category:** Google Integration  
**Type:** Backend  
**Priority:** P2  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-061

**Description:**
Create tool for agents to download and analyze Drive files.

**Acceptance Criteria:**
- [ ] Tool: `gdrive_download`
- [ ] Parameters: file_id
- [ ] Downloads file content
- [ ] Returns text content (for PDFs, Docs)
- [ ] Handles binary files (images, etc.)

**Technical Notes:**
- Export Google Docs to text/PDF
- Parse downloaded content
- Cache downloaded files temporarily

**Files to Create/Modify:**
- `backend/app/tools/integration/gdrive_tools.py`

---

### TASK-P2-063: Google Drive OAuth Frontend (Connect)
**Category:** Google Integration  
**Type:** Frontend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-052

**Description:**
Create UI to connect Google Drive (similar to Calendar).

**Acceptance Criteria:**
- [ ] "Connect Google Drive" button
- [ ] OAuth popup flow
- [ ] Handle callback
- [ ] Show connected status
- [ ] Disconnect option

**Technical Notes:**
- Reuse OAuth popup logic from Calendar
- Same flow, different scopes

**Files to Create/Modify:**
- `frontend/components/integrations/GoogleDriveConnect.tsx`

---

### TASK-P2-064: Drive Integration Detail Page
**Category:** Google Integration  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-063

**Description:**
Create detail page for Google Drive integration settings.

**Acceptance Criteria:**
- [ ] Show connected account
- [ ] Synced files count
- [ ] Storage used
- [ ] "Browse Drive" button
- [ ] "Sync Settings" button
- [ ] Disconnect option

**Technical Notes:**
- Route: `/integrations/google-drive/:id`
- Show stats from backend

**Files to Create/Modify:**
- `frontend/app/(dashboard)/integrations/google-drive/[id]/page.tsx`

---

## 5. Custom API Integration (11 Tasks)

### TASK-P2-065: Custom API Configuration Schema
**Category:** Custom API  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** None

**Description:**
Define schema for custom API integration configuration.

**Acceptance Criteria:**
- [ ] Schema supports: base_url, auth_type, headers, endpoints
- [ ] Auth types: none, bearer, api_key, basic
- [ ] Endpoint definitions: method, path, parameters
- [ ] Validation for URLs and auth values
- [ ] Pydantic schema for type safety

**Technical Notes:**
- Store in `integrations.config` as JSON
- Example config:
```json
{
  "base_url": "https://api.example.com",
  "auth_type": "bearer",
  "auth_value": "encrypted_token",
  "headers": {"Content-Type": "application/json"},
  "endpoints": [
    {
      "name": "get_users",
      "method": "GET",
      "path": "/users",
      "params": ["limit", "offset"]
    }
  ]
}
```

**Files to Create/Modify:**
- `backend/app/schemas/integration.py` - Add CustomAPIConfig schema
- `backend/app/integrations/apis/custom_api.py`

---

### TASK-P2-066: API Configuration Wizard UI
**Category:** Custom API  
**Type:** Frontend  
**Priority:** P0  
**Estimate:** 5 hours  
**Dependencies:** TASK-P2-065

**Description:**
Create multi-step wizard to configure custom API integration.

**Acceptance Criteria:**
- [ ] Step 1: API Name & Base URL
- [ ] Step 2: Authentication (type selector, credentials)
- [ ] Step 3: Headers (key-value pairs)
- [ ] Step 4: Test endpoint
- [ ] Step 5: Define custom endpoints (optional)
- [ ] Progress indicator
- [ ] Save configuration

**Technical Notes:**
- Route: `/integrations/new?type=custom_api`
- Validate URL format
- Mask auth values (show *****)
- Test connection before saving

**UI Components:**
- `APIConfigWizard`
- `AuthTypeSelector`
- `HeaderEditor`
- `EndpointDefiner`

**Files to Create/Modify:**
- `frontend/app/(dashboard)/integrations/new/custom-api/page.tsx`
- `frontend/components/integrations/APIConfigWizard.tsx`
- `frontend/components/integrations/AuthTypeSelector.tsx`

---

### TASK-P2-067: Connection Testing Endpoint
**Category:** Custom API  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-065

**Description:**
Create endpoint to test custom API connections before saving.

**Acceptance Criteria:**
- [ ] Endpoint: `POST /api/integrations/custom-api/test`
- [ ] Test HTTP connection to base_url
- [ ] Test authentication
- [ ] Validate response format
- [ ] Return success/error with details
- [ ] Timeout: 10 seconds

**Technical Notes:**
- Use `httpx` library for async HTTP
- Test with HEAD or GET request
- Check response status code (200-299 = success)
- Return: `{ "success": true, "status_code": 200, "response_time_ms": 150 }`

**API Endpoints:**
- `POST /api/integrations/custom-api/test`
  - Request: `CustomAPIConfig` (without encryption)
  - Response: `{ "success": bool, "message": "...", "details": {...} }`

**Files to Create/Modify:**
- `backend/app/api/v1/integrations.py`
- `backend/app/integrations/apis/custom_api.py` - Add test_connection()

---

### TASK-P2-068: Custom API Tool Executor
**Category:** Custom API  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-067

**Description:**
Create generic tool executor to call custom API endpoints.

**Acceptance Criteria:**
- [ ] Tool: `custom_api_call`
- [ ] Parameters: integration_id, endpoint_name, params
- [ ] Support GET, POST, PUT, DELETE methods
- [ ] Inject authentication (headers/bearer/basic)
- [ ] Parse JSON responses
- [ ] Handle errors gracefully
- [ ] Return response data

**Technical Notes:**
- Use integration config to build request
- Add auth headers based on auth_type
- Timeout: 30 seconds
- Validate response is JSON
- Handle rate limits (429 status)

**Files to Create/Modify:**
- `backend/app/tools/integration/api_tools.py`
- `backend/app/tools/registry.py`

---

### TASK-P2-069: Rate Limiting per Integration
**Category:** Custom API  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-068

**Description:**
Implement rate limiting for custom API calls to prevent abuse.

**Acceptance Criteria:**
- [ ] Track API calls per integration per user
- [ ] Limit: 100 calls/hour per integration (Free), 1000 (Pro)
- [ ] Return 429 when limit exceeded
- [ ] Include retry-after header
- [ ] Reset counter hourly

**Technical Notes:**
- Use Redis for rate limit tracking
- Key: `api_rate_limit:{integration_id}:{hour}`
- Increment on each call
- Check before executing tool

**Files to Create/Modify:**
- `backend/app/core/rate_limiting.py`
- `backend/app/tools/integration/api_tools.py`

---

### TASK-P2-070: Error Handling & Retries
**Category:** Custom API  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-069

**Description:**
Implement retry logic and error handling for API failures.

**Acceptance Criteria:**
- [ ] Retry on network errors (max 3 attempts)
- [ ] Exponential backoff (1s, 2s, 4s)
- [ ] Don't retry on 4xx errors (client errors)
- [ ] Retry on 5xx errors (server errors)
- [ ] Log all API errors
- [ ] Return user-friendly error messages

**Technical Notes:**
- Use `tenacity` library for retry logic
- Retry conditions: `httpx.NetworkError`, `status >= 500`
- Max retries: 3
- Log: request URL, status, error message

**Files to Create/Modify:**
- `backend/app/integrations/apis/custom_api.py`

---

### TASK-P2-071: Request/Response Logging
**Category:** Custom API  
**Type:** Backend  
**Priority:** P2  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-070

**Description:**
Log all API requests and responses for debugging and audit.

**Acceptance Criteria:**
- [ ] Table: `api_request_logs`
- [ ] Log: integration_id, user_id, endpoint, method, status, response_time, timestamp
- [ ] Don't log sensitive data (auth headers, body if contains secrets)
- [ ] Retention: 30 days
- [ ] Queryable by user/integration

**Technical Notes:**
- Create lightweight logs (no full body unless error)
- Store in PostgreSQL
- Background cleanup job for old logs

**Files to Create/Modify:**
- `backend/app/models/api_logs.py`
- `backend/app/integrations/apis/custom_api.py` - Add logging

---

### TASK-P2-072: API Request Builder UI
**Category:** Custom API  
**Type:** Frontend  
**Priority:** P2  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-066

**Description:**
Create UI to define and test custom API endpoints visually.

**Acceptance Criteria:**
- [ ] Add endpoint form: name, method, path, params
- [ ] Parameter definitions (name, type, required)
- [ ] Test endpoint with sample values
- [ ] View response
- [ ] Save endpoint definition
- [ ] Edit/delete endpoints

**Technical Notes:**
- Similar to Postman/Insomnia UI
- Show response in JSON viewer
- Validate path format (must start with /)

**UI Components:**
- `EndpointBuilder`
- `ParameterEditor`
- `ResponseViewer`

**Files to Create/Modify:**
- `frontend/components/integrations/EndpointBuilder.tsx`
- `frontend/components/integrations/ResponseViewer.tsx`

---

### TASK-P2-073: Security Validation for Custom APIs
**Category:** Custom API  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-067

**Description:**
Implement security checks for custom API configurations.

**Acceptance Criteria:**
- [ ] Validate base_url is HTTPS (block HTTP)
- [ ] Block internal/private IPs (SSRF protection)
- [ ] Validate auth credentials are not empty
- [ ] Sanitize headers (block dangerous values)
- [ ] Check URL against blocklist (known bad domains)
- [ ] Warn on self-signed certificates

**Technical Notes:**
- Check URL against private IP ranges: 127.0.0.1, 192.168.x.x, 10.x.x.x, 172.16-31.x.x
- Use `ipaddress` library for IP validation
- Require HTTPS for production

**Files to Create/Modify:**
- `backend/app/core/security_validators.py`
- `backend/app/integrations/apis/custom_api.py`

---

### TASK-P2-074: Custom API Detail Page
**Category:** Custom API  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-072

**Description:**
Create detail page for custom API integration.

**Acceptance Criteria:**
- [ ] Show API name, base URL, auth type
- [ ] List defined endpoints
- [ ] "Test Endpoint" button
- [ ] Usage stats (calls this month)
- [ ] Edit configuration
- [ ] Disconnect/delete

**Technical Notes:**
- Route: `/integrations/custom-api/:id`
- Show request logs (last 10)

**Files to Create/Modify:**
- `frontend/app/(dashboard)/integrations/custom-api/[id]/page.tsx`

---

### TASK-P2-075: API Documentation Generator (Optional)
**Category:** Custom API  
**Type:** Frontend  
**Priority:** P3  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-074

**Description:**
Generate API documentation from defined endpoints for agent use.

**Acceptance Criteria:**
- [ ] Generate markdown docs from endpoint definitions
- [ ] Include: endpoint name, method, path, parameters, example
- [ ] Agent can reference docs in system prompt
- [ ] Export as file

**Technical Notes:**
- Auto-generate tool descriptions for agent
- Format: OpenAPI-like documentation

**Files to Create/Modify:**
- `frontend/components/integrations/APIDocumentation.tsx`

---

## 6. Agent Sharing (9 Tasks)

### TASK-P2-076: Agent Sharing Schema
**Category:** Agent Sharing  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 2 hours  
**Dependencies:** None

**Description:**
Create database schema for agent sharing and access control.

**Acceptance Criteria:**
- [ ] Add column to `agents`: is_public, share_token
- [ ] Table: `agent_shares` (agent_id, share_token, access_level, expires_at)
- [ ] Access levels: view, use, edit
- [ ] Public links never expire (unless revoked)
- [ ] Generate unique share tokens

**Technical Notes:**
- share_token: UUID or random alphanumeric (e.g., `abc123xyz`)
- URL format: `https://agentforge.com/shared/agents/{share_token}`

**Files to Create/Modify:**
- `backend/app/models/agent.py`
- `backend/alembic/versions/003_agent_sharing.py`

---

### TASK-P2-077: Public Link Generation
**Category:** Agent Sharing  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-076

**Description:**
Create endpoint to generate public share links for agents.

**Acceptance Criteria:**
- [ ] Endpoint: `POST /api/agents/:id/share`
- [ ] Generate unique share_token
- [ ] Set access level (view, use)
- [ ] Return public URL
- [ ] Update agent.is_public flag
- [ ] Store in agent_shares table

**Technical Notes:**
- Token: `secrets.token_urlsafe(16)`
- Check if agent already has share token
- Return: `{ "share_url": "https://agentforge.com/shared/agents/abc123xyz" }`

**API Endpoints:**
- `POST /api/agents/:id/share`
  - Request: `{ "access_level": "use" }`
  - Response: `{ "share_url": "...", "share_token": "..." }`

**Files to Create/Modify:**
- `backend/app/api/v1/agents.py`
- `backend/app/services/agent_service.py`

---

### TASK-P2-078: Access Token System
**Category:** Agent Sharing  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-077

**Description:**
Implement token-based access for public agents (no auth required).

**Acceptance Criteria:**
- [ ] Validate share_token on access
- [ ] Check token hasn't been revoked
- [ ] Allow access without user authentication
- [ ] Track anonymous usage
- [ ] Rate limit by IP (prevent abuse)

**Technical Notes:**
- Lookup agent by share_token
- No JWT required for public access
- Rate limit: 20 requests/hour per IP for anonymous users

**Files to Create/Modify:**
- `backend/app/api/deps.py` - Add get_agent_by_token()
- `backend/app/core/rate_limiting.py`

---

### TASK-P2-079: Public Agent Page (No Auth)
**Category:** Agent Sharing  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-078

**Description:**
Create public-facing agent page accessible without login.

**Acceptance Criteria:**
- [ ] Route: `/shared/agents/:token`
- [ ] Display agent name, avatar, description
- [ ] Chat interface (no auth required)
- [ ] Limited functionality (no file upload, no integrations)
- [ ] "Create Your Own Agent" CTA
- [ ] Anonymous usage tracking

**Technical Notes:**
- Fetch agent by share_token: `GET /api/public/agents/:token`
- Show watermark: "Powered by AgentForge"
- Link to sign up page

**Files to Create/Modify:**
- `frontend/app/shared/agents/[token]/page.tsx`
- `frontend/components/shared/PublicAgentPage.tsx`
- `backend/app/api/v1/public.py` - Public endpoints

---

### TASK-P2-080: Embed Widget Option
**Category:** Agent Sharing  
**Type:** Frontend  
**Priority:** P2  
**Estimate:** 4 hours  
**Dependencies:** TASK-P2-079

**Description:**
Create embeddable widget for shared agents (iframe or JS snippet).

**Acceptance Criteria:**
- [ ] Generate embed code (iframe)
- [ ] Responsive widget (adjusts to container)
- [ ] Chat interface in widget
- [ ] Customizable: theme, width, height
- [ ] CORS support for embedding
- [ ] "Powered by AgentForge" badge

**Technical Notes:**
- Embed URL: `https://agentforge.com/embed/agents/:token`
- Customization via query params: `?theme=light&width=400&height=600`
- Use postMessage for cross-origin communication

**Files to Create/Modify:**
- `frontend/app/embed/agents/[token]/page.tsx`
- `frontend/components/embed/EmbedWidget.tsx`
- `frontend/components/agents/EmbedCodeGenerator.tsx`

---

### TASK-P2-081: Usage Tracking for Shared Agents
**Category:** Agent Sharing  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-078

**Description:**
Track usage metrics for shared agents (views, messages, unique users).

**Acceptance Criteria:**
- [ ] Track: views, messages sent, unique IPs
- [ ] Table: `agent_share_usage`
- [ ] Aggregate daily
- [ ] Display on agent detail page (owner only)
- [ ] Chart: usage over time

**Technical Notes:**
- Increment counters on each access/message
- Store daily aggregates
- Owner can see who's using their agent (anonymous stats)

**Files to Create/Modify:**
- `backend/app/models/agent_sharing.py` - Add usage tracking table
- `backend/app/api/v1/agents.py` - Stats endpoint

---

### TASK-P2-082: Share Settings UI
**Category:** Agent Sharing  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-077

**Description:**
Create UI to manage agent sharing settings.

**Acceptance Criteria:**
- [ ] "Share" button on agent page
- [ ] Toggle: Private / Public
- [ ] Generate share link button
- [ ] Copy link to clipboard
- [ ] Access level selector (view / use)
- [ ] Revoke access button
- [ ] Embed code generator

**Technical Notes:**
- Show modal with sharing options
- Copy link with toast notification
- Preview public page

**UI Components:**
- `ShareModal`
- `ShareLinkInput`
- `AccessLevelSelector`

**Files to Create/Modify:**
- `frontend/components/agents/ShareModal.tsx`
- `frontend/components/agents/ShareSettings.tsx`

---

### TASK-P2-083: Revoke Access Flow
**Category:** Agent Sharing  
**Type:** Backend + Frontend  
**Priority:** P1  
**Estimate:** 2 hours  
**Dependencies:** TASK-P2-082

**Description:**
Allow owners to revoke public access to shared agents.

**Acceptance Criteria:**
- [ ] "Revoke Access" button with confirmation
- [ ] Delete share_token from agent
- [ ] Set is_public to false
- [ ] Invalidate all active sessions for that agent
- [ ] Public link returns 404 after revocation

**Technical Notes:**
- Endpoint: `DELETE /api/agents/:id/share`
- Set share_token to NULL
- Show confirmation: "This will break existing links"

**Files to Create/Modify:**
- `frontend/components/agents/RevokeAccessModal.tsx`
- `backend/app/api/v1/agents.py` - DELETE share endpoint

---

### TASK-P2-084: Shared Agent Analytics Dashboard
**Category:** Agent Sharing  
**Type:** Frontend  
**Priority:** P2  
**Estimate:** 3 hours  
**Dependencies:** TASK-P2-081

**Description:**
Display analytics for shared agent usage (owner view).

**Acceptance Criteria:**
- [ ] Chart: messages per day
- [ ] Metric: total views
- [ ] Metric: total messages
- [ ] Metric: unique users (IPs)
- [ ] Top referring domains (if embedded)
- [ ] Geographic distribution (optional)

**Technical Notes:**
- Fetch from `GET /api/agents/:id/share/analytics`
- Use Chart.js or Recharts for visualization
- Show last 30 days

**UI Components:**
- `ShareAnalytics`
- `UsageChart`

**Files to Create/Modify:**
- `frontend/app/(dashboard)/agents/[id]/analytics/page.tsx`
- `frontend/components/agents/ShareAnalytics.tsx`
- `backend/app/api/v1/agents.py` - Analytics endpoint

---

## Phase 2 Completion Checklist

### Infrastructure
- [ ] All tasks completed and tested
- [ ] Stripe webhooks configured and verified
- [ ] Google OAuth apps approved (or in test mode)
- [ ] Database migrations applied
- [ ] Environment variables configured

### Backend
- [ ] All API endpoints documented in Postman/Swagger
- [ ] Unit tests written for critical paths
- [ ] Error handling tested
- [ ] Rate limiting verified
- [ ] Security audit passed

### Frontend
- [ ] All pages responsive (mobile/desktop)
- [ ] Loading states implemented
- [ ] Error boundaries in place
- [ ] Accessibility checked (WCAG AA)
- [ ] Cross-browser tested (Chrome, Safari, Firefox)

### Integration Testing
- [ ] End-to-end billing flow tested
- [ ] Google Calendar OAuth flow tested
- [ ] Google Drive sync tested
- [ ] Custom API integration tested
- [ ] Agent sharing tested (public access)

### Documentation
- [ ] User guide updated
- [ ] API documentation complete
- [ ] Deployment guide updated
- [ ] Security best practices documented

### Performance
- [ ] Page load times < 2s
- [ ] API response times < 500ms (p95)
- [ ] Database queries optimized
- [ ] Caching implemented where appropriate

### Monitoring
- [ ] Error tracking configured (Sentry)
- [ ] Analytics events tracked
- [ ] CloudWatch alarms set up
- [ ] Performance monitoring enabled

---

**End of Phase 2 Task Breakdown**

**Next Steps:**
1. Review and prioritize tasks with team
2. Assign tasks to developers
3. Set up project board (Jira/Linear/GitHub Projects)
4. Begin Sprint 1 (Week 7)

**Estimated Timeline:**
- Week 7: Billing foundation + Agent builder UI
- Week 8: Google Calendar integration + Agent tools
- Week 9: Google Drive integration + Custom APIs
- Week 10: Agent sharing + Testing + Polish

**Total Estimated Hours:** 248-294 hours (with 2-3 developers: ~4 weeks)
