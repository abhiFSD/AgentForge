# AgentForge - Phase 3 Detailed Task Breakdown

**Version:** 1.0  
**Date:** February 12, 2026  
**Phase:** 3 - Power Features (Weeks 11-14)  
**Total Tasks:** 77  
**Total Estimated Hours:** 440-520 hours

---

## Summary Table

| Category | Tasks | Hours | Priority Distribution | Security Critical |
|----------|-------|-------|----------------------|-------------------|
| 1. Database Connections | 18 | 100-120 | P0: 10, P1: 6, P2: 2 | ✅ YES |
| 2. SSH Execution | 18 | 110-130 | P0: 11, P1: 5, P2: 2 | ✅ YES |
| 3. Team Workspaces | 15 | 85-100 | P0: 6, P1: 7, P2: 2 | Moderate |
| 4. Agent Marketplace | 14 | 80-95 | P0: 4, P1: 8, P2: 2 | Low |
| 5. Public API | 12 | 65-75 | P0: 5, P1: 6, P2: 1 | Moderate |
| **TOTAL** | **77** | **440-520** | **P0: 36, P1: 32, P2: 9** | **High** |

---

## 1. Database Connections (18 tasks)

### TASK-P3-001: Database Integration Data Model
**Category:** Database  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** None  
**Description:**
Create comprehensive data model for database integrations with support for multiple database types.

**Acceptance Criteria:**
- [ ] Extend `integrations` table with database-specific fields
- [ ] Support connection types: PostgreSQL, MySQL, SQLite (read-only)
- [ ] Store connection pool configuration
- [ ] Add `read_only_enforced` flag
- [ ] Create `db_query_logs` table for audit trail
- [ ] Add `db_blocked_keywords` configuration table

**Security Considerations:**
- Connection strings must be encrypted at rest using Fernet encryption
- Passwords stored separately from connection metadata
- SSL/TLS requirement flag for production databases
- Rate limiting metadata per integration

**Technical Notes:**
```python
# Extended Integration model for databases
class DatabaseIntegration:
    type: DatabaseType  # postgres, mysql, sqlite
    host: str
    port: int
    database: str
    username: str
    encrypted_password: str
    ssl_enabled: bool
    connection_pool_size: int = 5
    max_query_timeout_seconds: int = 30
    max_result_rows: int = 1000
    read_only_enforced: bool = True
    allowed_schemas: List[str] = []  # Empty = all schemas
```

---

### TASK-P3-002: Credential Encryption Service
**Category:** Database  
**Type:** Security  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-001  
**Description:**
Implement secure encryption/decryption service for database credentials using AWS KMS or Fernet.

**Acceptance Criteria:**
- [ ] Encrypt credentials before storing in database
- [ ] Decrypt credentials only in memory (never log)
- [ ] Use unique encryption key per user (optional)
- [ ] Implement key rotation mechanism
- [ ] Handle encryption failures gracefully
- [ ] Audit log for credential access

**Security Considerations:**
- CRITICAL: Never log decrypted credentials
- Use AWS KMS for production, Fernet for development
- Implement key rotation every 90 days
- Credentials decrypted only at execution time
- Clear credentials from memory after use

**Technical Notes:**
```python
# app/core/encryption.py
from cryptography.fernet import Fernet
import os

class CredentialEncryption:
    def __init__(self):
        self.key = os.environ['ENCRYPTION_KEY'].encode()
        self.cipher = Fernet(self.key)
    
    def encrypt(self, plaintext: str) -> str:
        return self.cipher.encrypt(plaintext.encode()).decode()
    
    def decrypt(self, ciphertext: str) -> str:
        return self.cipher.decrypt(ciphertext.encode()).decode()
```

---

### TASK-P3-003: PostgreSQL Connector Implementation
**Category:** Database  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 6 hours  
**Dependencies:** TASK-P3-002  
**Description:**
Implement PostgreSQL connector with connection pooling, read-only enforcement, and security controls.

**Acceptance Criteria:**
- [ ] Create PostgreSQLProxy class extending DatabaseProxy
- [ ] Implement connection pooling (psycopg2 pool)
- [ ] Force read-only transactions at connection level
- [ ] Set statement timeout for all queries
- [ ] Handle connection failures with retry logic
- [ ] Support SSL/TLS connections
- [ ] Validate connection on creation

**Security Considerations:**
- CRITICAL: Set `default_transaction_read_only=on` at connection level
- Use `SET SESSION CHARACTERISTICS AS TRANSACTION READ ONLY`
- Validate SSL certificate if SSL enabled
- Block connections to system databases (postgres, template0, template1)
- Enforce minimum PostgreSQL version (10+)

**Technical Notes:**
```python
# app/integrations/databases/postgresql.py
import psycopg2
from psycopg2 import pool

class PostgreSQLProxy(DatabaseProxy):
    def __init__(self, config: Dict):
        self.connection_pool = psycopg2.pool.SimpleConnectionPool(
            1, 5,
            host=config['host'],
            port=config['port'],
            database=config['database'],
            user=config['username'],
            password=decrypt(config['password']),
            sslmode='require' if config['ssl_enabled'] else 'prefer',
            options='-c default_transaction_read_only=on'
        )
    
    def get_connection(self):
        conn = self.connection_pool.getconn()
        conn.set_session(readonly=True)
        return conn
```

---

### TASK-P3-004: MySQL Connector Implementation
**Category:** Database  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 6 hours  
**Dependencies:** TASK-P3-002  
**Description:**
Implement MySQL connector with read-only enforcement and connection pooling.

**Acceptance Criteria:**
- [ ] Create MySQLProxy class
- [ ] Implement connection pooling (mysql-connector-python)
- [ ] Enforce read-only mode: `SET SESSION TRANSACTION READ ONLY`
- [ ] Set query timeout: `SET SESSION max_execution_time`
- [ ] Handle MySQL-specific errors
- [ ] Support SSL connections

**Security Considerations:**
- Set read-only immediately after connection
- Block `GRANT`, `REVOKE`, system procedures
- Validate MySQL version (5.7+)
- SSL certificate validation
- Prevent access to mysql.user table

**Technical Notes:**
```python
# app/integrations/databases/mysql.py
import mysql.connector
from mysql.connector import pooling

class MySQLProxy(DatabaseProxy):
    def __init__(self, config: Dict):
        self.pool = pooling.MySQLConnectionPool(
            pool_name="happen_pool",
            pool_size=5,
            host=config['host'],
            port=config['port'],
            database=config['database'],
            user=config['username'],
            password=decrypt(config['password']),
            ssl_disabled=not config['ssl_enabled']
        )
    
    def get_connection(self):
        conn = self.pool.get_connection()
        cursor = conn.cursor()
        cursor.execute("SET SESSION TRANSACTION READ ONLY")
        cursor.execute("SET SESSION max_execution_time = 30000")
        cursor.close()
        return conn
```

---

### TASK-P3-005: SQL Query Parser & Validator
**Category:** Database  
**Type:** Security  
**Priority:** P0  
**Estimate:** 8 hours  
**Dependencies:** TASK-P3-003  
**Description:**
Implement comprehensive SQL query validation to enforce read-only access and block dangerous operations.

**Acceptance Criteria:**
- [ ] Parse SQL using `sqlparse` library
- [ ] Block non-SELECT statements (INSERT, UPDATE, DELETE, DROP, etc.)
- [ ] Block system functions (USER(), DATABASE(), LOAD_FILE())
- [ ] Detect and block SQL injection patterns
- [ ] Allow only single statements (block stacked queries)
- [ ] Validate query length (max 10,000 characters)
- [ ] Remove SQL comments before validation

**Security Considerations:**
- CRITICAL: This is the primary defense against malicious queries
- Block all DML/DDL statements
- Prevent information_schema abuse
- Block sleep() and benchmark() to prevent DoS
- Detect comment-based SQL injection evasion
- Block subqueries that might contain DML

**Technical Notes:**
```python
# app/integrations/databases/query_validator.py
import sqlparse
import re

class SQLQueryValidator:
    BLOCKED_KEYWORDS = [
        'INSERT', 'UPDATE', 'DELETE', 'DROP', 'CREATE', 'ALTER',
        'TRUNCATE', 'GRANT', 'REVOKE', 'EXEC', 'EXECUTE',
        'INTO OUTFILE', 'LOAD_FILE', 'LOAD DATA',
        'xp_', 'sp_', 'pg_sleep', 'benchmark'
    ]
    
    BLOCKED_FUNCTIONS = [
        'SLEEP', 'BENCHMARK', 'WAITFOR', 'DBMS_LOCK',
        'PG_SLEEP', 'USER()', 'CURRENT_USER', 'SESSION_USER'
    ]
    
    def validate(self, query: str) -> tuple[bool, str]:
        # 1. Length check
        if len(query) > 10000:
            return False, "Query too long"
        
        # 2. Remove comments
        query_clean = self._remove_comments(query)
        
        # 3. Parse query
        parsed = sqlparse.parse(query_clean)
        if len(parsed) != 1:
            return False, "Multiple statements not allowed"
        
        stmt = parsed[0]
        
        # 4. Must be SELECT
        if stmt.get_type() != 'SELECT':
            return False, f"Only SELECT allowed, got {stmt.get_type()}"
        
        # 5. Check blocked keywords
        query_upper = query_clean.upper()
        for keyword in self.BLOCKED_KEYWORDS:
            if keyword in query_upper:
                return False, f"Keyword '{keyword}' not allowed"
        
        # 6. Check blocked functions
        for func in self.BLOCKED_FUNCTIONS:
            if func in query_upper:
                return False, f"Function '{func}' not allowed"
        
        return True, "Valid"
    
    def _remove_comments(self, query: str) -> str:
        # Remove -- comments
        query = re.sub(r'--.*?$', '', query, flags=re.MULTILINE)
        # Remove /* */ comments
        query = re.sub(r'/\*.*?\*/', '', query, flags=re.DOTALL)
        return query
```

---

### TASK-P3-006: Query Execution Engine with Timeout
**Category:** Database  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 5 hours  
**Dependencies:** TASK-P3-005  
**Description:**
Implement query execution with strict timeout, result size limits, and error handling.

**Acceptance Criteria:**
- [ ] Execute query with configurable timeout (default 30s)
- [ ] Limit result rows (max 1000)
- [ ] Limit result size in bytes (max 10MB)
- [ ] Cancel query if timeout exceeded
- [ ] Stream results for large datasets
- [ ] Handle database-specific errors gracefully

**Security Considerations:**
- Prevent resource exhaustion (DoS)
- Kill long-running queries automatically
- Limit memory usage for large result sets
- Log all query executions for audit
- Never return internal error details to user

**Technical Notes:**
```python
# app/integrations/databases/executor.py
import signal
from contextlib import contextmanager

class QueryExecutor:
    MAX_ROWS = 1000
    MAX_RESULT_SIZE_MB = 10
    TIMEOUT_SECONDS = 30
    
    async def execute(self, proxy: DatabaseProxy, query: str) -> Dict:
        # 1. Validate query
        valid, error = proxy.validator.validate(query)
        if not valid:
            return {"success": False, "error": error}
        
        # 2. Execute with timeout
        try:
            conn = proxy.get_connection()
            cursor = conn.cursor(dictionary=True)
            
            # Set timeout at DB level
            cursor.execute(f"SET statement_timeout = {self.TIMEOUT_SECONDS * 1000}")
            
            # Execute query
            cursor.execute(query)
            
            # Fetch limited results
            results = cursor.fetchmany(self.MAX_ROWS + 1)
            
            truncated = len(results) > self.MAX_ROWS
            if truncated:
                results = results[:self.MAX_ROWS]
            
            # Check result size
            result_size = len(json.dumps(results))
            if result_size > self.MAX_RESULT_SIZE_MB * 1024 * 1024:
                return {"success": False, "error": "Result too large"}
            
            return {
                "success": True,
                "rows": results,
                "row_count": len(results),
                "truncated": truncated
            }
            
        except TimeoutError:
            return {"success": False, "error": "Query timeout"}
        except Exception as e:
            logger.error(f"Query execution error: {e}")
            return {"success": False, "error": "Query failed"}
        finally:
            cursor.close()
            conn.close()
```

---

### TASK-P3-007: Schema Introspection Tool
**Category:** Database  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 5 hours  
**Dependencies:** TASK-P3-003  
**Description:**
Implement tool to inspect database schema (tables, columns, types) for agent context.

**Acceptance Criteria:**
- [ ] Tool: `db_get_schema`
- [ ] List all tables in allowed schemas
- [ ] Get columns, data types, constraints for each table
- [ ] Return primary keys and foreign keys
- [ ] Format schema in LLM-friendly text
- [ ] Cache schema for 1 hour

**Security Considerations:**
- Only show schemas user has access to
- Don't expose system tables
- Cache to prevent excessive DB queries
- Limit to 100 tables max

**Technical Notes:**
```python
# app/tools/integration/db_schema.py

class DatabaseSchemaInspector:
    def get_schema(self, integration_id: UUID, user_id: UUID) -> str:
        proxy = self._get_proxy(integration_id, user_id)
        
        # Get tables
        tables = proxy.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
        
        schema_text = "Database Schema:\n\n"
        
        for table in tables:
            table_name = table['table_name']
            
            # Get columns
            columns = proxy.execute(f"""
                SELECT column_name, data_type, is_nullable 
                FROM information_schema.columns 
                WHERE table_name = '{table_name}'
            """)
            
            schema_text += f"Table: {table_name}\n"
            for col in columns:
                nullable = "NULL" if col['is_nullable'] == 'YES' else "NOT NULL"
                schema_text += f"  - {col['column_name']}: {col['data_type']} {nullable}\n"
            schema_text += "\n"
        
        return schema_text
```

---

### TASK-P3-008: Database Query Tool for Agents
**Category:** Database  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-006  
**Description:**
Implement `db_query` tool that agents can call to execute read-only SQL queries.

**Acceptance Criteria:**
- [ ] Tool definition with parameters: integration_id, query
- [ ] Execute query through validator and executor
- [ ] Return results in structured format
- [ ] Include execution time in response
- [ ] Handle errors and return clear messages
- [ ] Log all executions for audit

**Security Considerations:**
- Verify user owns the integration
- Verify user has permission to use database integrations (Pro plan)
- Rate limit: 100 queries per day per integration
- All security controls from validator apply

**Technical Notes:**
```python
# app/tools/integration/db_query.py

TOOL_DEFINITION = {
    "name": "db_query",
    "description": "Execute a read-only SQL query on a connected database",
    "parameters": {
        "integration_id": {
            "type": "string",
            "description": "ID of the database integration"
        },
        "query": {
            "type": "string",
            "description": "SQL SELECT query to execute"
        }
    }
}

async def execute_db_query(integration_id: str, query: str, user_id: UUID) -> Dict:
    # Verify ownership
    integration = verify_integration_ownership(integration_id, user_id)
    
    # Check permission
    if not has_permission(user, Permission.USE_DATABASE_INTEGRATION):
        return {"error": "Requires Pro plan"}
    
    # Execute
    result = await QueryExecutor().execute(proxy, query)
    
    # Log
    log_query_execution(user_id, integration_id, query, result)
    
    return result
```

---

### TASK-P3-009: Database Connection Testing Endpoint
**Category:** Database  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P3-003  
**Description:**
Create endpoint to test database connection before saving configuration.

**Acceptance Criteria:**
- [ ] `POST /api/integrations/database/test` endpoint
- [ ] Accept connection params (don't save yet)
- [ ] Attempt connection with timeout
- [ ] Execute test query: `SELECT 1`
- [ ] Return success/failure with details
- [ ] Log test attempts

**Security Considerations:**
- Don't store credentials on test
- Rate limit: 10 tests per hour per user
- Timeout: 10 seconds max
- Don't expose internal error messages

**Technical Notes:**
```python
@router.post("/integrations/database/test")
async def test_database_connection(
    config: DatabaseConfigTest,
    user: User = Depends(get_current_user)
):
    try:
        proxy = get_database_proxy(config.type, config.dict())
        conn = proxy.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        
        return {
            "success": True,
            "message": "Connection successful",
            "database_version": conn.server_version
        }
    except Exception as e:
        return {
            "success": False,
            "message": "Connection failed",
            "details": sanitize_error(e)
        }
```

---

### TASK-P3-010: Query Audit Logging System
**Category:** Database  
**Type:** Security  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-006  
**Description:**
Implement comprehensive audit logging for all database query executions.

**Acceptance Criteria:**
- [ ] Create `db_query_audit_logs` table
- [ ] Log: user_id, integration_id, query, result_rows, duration, success, error
- [ ] Log timestamp and IP address
- [ ] API endpoint to view query history
- [ ] Retention: 90 days
- [ ] Export logs to CSV/JSON

**Security Considerations:**
- CRITICAL: Log all query attempts (success and failure)
- Never log credentials
- Store full query text for forensics
- Alert on suspicious patterns (many failures, blocked keywords)
- Provide audit logs to Pro/Team users only

**Technical Notes:**
```python
# app/models/db_query_log.py

class DBQueryAuditLog(Base):
    __tablename__ = "db_query_audit_logs"
    
    id = Column(UUID, primary_key=True)
    user_id = Column(UUID, ForeignKey("users.id"))
    integration_id = Column(UUID, ForeignKey("integrations.id"))
    query = Column(Text)
    success = Column(Boolean)
    rows_returned = Column(Integer)
    duration_ms = Column(Integer)
    error_message = Column(String)
    ip_address = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Indexes
    __table_args__ = (
        Index('idx_user_created', 'user_id', 'created_at'),
        Index('idx_integration_created', 'integration_id', 'created_at'),
    )
```

---

### TASK-P3-011: Blocked Keywords Configuration
**Category:** Database  
**Type:** Backend  
**Priority:** P2  
**Estimate:** 3 hours  
**Dependencies:** TASK-P3-005  
**Description:**
Create system to manage and update blocked SQL keywords dynamically.

**Acceptance Criteria:**
- [ ] `db_blocked_keywords` table
- [ ] Default keyword list on initialization
- [ ] API to add/remove keywords (admin only)
- [ ] Real-time reload without restart
- [ ] Frontend UI to view blocked keywords

**Security Considerations:**
- Only admins can modify keyword list
- Changes logged in audit trail
- Test queries against updated keywords before applying

**Technical Notes:**
```python
# Default blocked keywords in config
DEFAULT_BLOCKED_KEYWORDS = [
    'DELETE', 'UPDATE', 'INSERT', 'DROP', 'CREATE',
    'ALTER', 'TRUNCATE', 'GRANT', 'REVOKE',
    'EXEC', 'EXECUTE', 'CALL', 'MERGE'
]

# Store in database for dynamic updates
class BlockedKeyword(Base):
    __tablename__ = "db_blocked_keywords"
    
    keyword = Column(String, primary_key=True)
    reason = Column(String)
    added_at = Column(DateTime, default=datetime.utcnow)
    added_by = Column(UUID, ForeignKey("users.id"))
```

---

### TASK-P3-012: Result Size Limit Enforcement
**Category:** Database  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P3-006  
**Description:**
Implement strict result size limits to prevent memory exhaustion.

**Acceptance Criteria:**
- [ ] Max rows: 1000 (configurable per plan)
- [ ] Max total result size: 10MB
- [ ] Stream large results to avoid loading all in memory
- [ ] Return truncation indicator
- [ ] Allow pagination for large results (future)

**Security Considerations:**
- Prevent memory exhaustion attacks
- Limit bandwidth consumption
- Track large query patterns for abuse detection

**Technical Notes:**
```python
class ResultSizeLimiter:
    PLAN_LIMITS = {
        'starter': {'max_rows': 500, 'max_size_mb': 5},
        'pro': {'max_rows': 1000, 'max_size_mb': 10},
        'team': {'max_rows': 5000, 'max_size_mb': 50}
    }
    
    def enforce_limits(self, results: List[Dict], user_plan: str) -> Dict:
        limits = self.PLAN_LIMITS[user_plan]
        
        # Row limit
        if len(results) > limits['max_rows']:
            truncated = True
            results = results[:limits['max_rows']]
        else:
            truncated = False
        
        # Size limit
        result_size = len(json.dumps(results))
        max_size = limits['max_size_mb'] * 1024 * 1024
        
        if result_size > max_size:
            raise ValueError("Result exceeds size limit")
        
        return {
            "rows": results,
            "truncated": truncated,
            "total_size_bytes": result_size
        }
```

---

### TASK-P3-013: Database Setup Wizard UI
**Category:** Database  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 6 hours  
**Dependencies:** TASK-P3-009  
**Description:**
Create step-by-step wizard UI for setting up database connections.

**Acceptance Criteria:**
- [ ] Step 1: Select database type (PostgreSQL/MySQL)
- [ ] Step 2: Enter connection details
- [ ] Step 3: Test connection
- [ ] Step 4: Configure security settings (SSL, read-only user)
- [ ] Step 5: Save and confirm
- [ ] Help text and examples throughout

**Security Considerations:**
- Show security warnings if SSL disabled
- Recommend creating read-only database user
- Provide SQL script to create read-only user
- Mask password input

**Technical Notes:**
```tsx
// components/integrations/DatabaseSetupWizard.tsx

const steps = [
  {
    title: "Select Database Type",
    component: DatabaseTypeSelector
  },
  {
    title: "Connection Details",
    component: ConnectionForm,
    help: "Use a read-only database user for security"
  },
  {
    title: "Test Connection",
    component: ConnectionTest
  },
  {
    title: "Security Settings",
    component: SecuritySettings
  },
  {
    title: "Confirm",
    component: Summary
  }
];
```

---

### TASK-P3-014: Query History UI Component
**Category:** Database  
**Type:** Frontend  
**Priority:** P2  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-010  
**Description:**
Create UI to view database query history and audit logs.

**Acceptance Criteria:**
- [ ] Table showing recent queries
- [ ] Columns: timestamp, query, rows, duration, status
- [ ] Filter by: success/failure, date range
- [ ] Search queries by content
- [ ] Export to CSV
- [ ] Syntax highlighting for queries

**Security Considerations:**
- Only show user's own queries
- Admins can view all queries (team plan)
- Mask sensitive data in queries (passwords in WHERE clauses)

**Technical Notes:**
```tsx
// components/integrations/QueryHistory.tsx

<DataTable
  columns={[
    { key: 'created_at', label: 'Time' },
    { key: 'query', label: 'Query', render: (q) => <SyntaxHighlight>{q}</SyntaxHighlight> },
    { key: 'rows_returned', label: 'Rows' },
    { key: 'duration_ms', label: 'Duration' },
    { key: 'success', label: 'Status', render: (s) => <StatusBadge success={s} /> }
  ]}
  data={queryHistory}
  filters={['success', 'date']}
  exportable
/>
```

---

### TASK-P3-015: Database Agent Template
**Category:** Database  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P3-008  
**Description:**
Create "Database Analyst" pre-built agent template specialized for SQL queries.

**Acceptance Criteria:**
- [ ] System prompt optimized for SQL generation
- [ ] Tools: db_query, db_get_schema
- [ ] Example queries in description
- [ ] Icon: 🗄️
- [ ] Category: Data & Analytics

**Security Considerations:**
- Prompt should emphasize read-only access
- Remind agent to validate queries before execution
- Include safety instructions in system prompt

**Technical Notes:**
```python
DATABASE_ANALYST_TEMPLATE = {
    "template_id": "database_analyst",
    "name": "Database Analyst",
    "avatar": "🗄️",
    "description": "Analyze data in your database using SQL queries. I can help you explore tables, aggregate data, and generate insights.",
    "system_prompt": """You are a helpful database analyst assistant.

You have access to read-only databases through the following tools:
- db_get_schema: Get the database schema (tables and columns)
- db_query: Execute SELECT queries

IMPORTANT SAFETY RULES:
1. ALWAYS start by calling db_get_schema to understand the database structure
2. ONLY use SELECT queries - never INSERT, UPDATE, DELETE, or DROP
3. Use LIMIT clauses to avoid returning too many rows
4. Explain the query you're about to run before executing it
5. If you're unsure, ask the user to confirm before running a complex query

When generating SQL:
- Use proper JOIN syntax
- Add WHERE clauses to filter results
- Use aggregate functions (COUNT, SUM, AVG) for summaries
- Always include LIMIT to prevent large result sets

Format query results in a readable table when possible.""",
    "default_tools": ["db_query", "db_get_schema"],
    "category": "data_analytics"
}
```

---

### TASK-P3-016: Connection Encryption Verification
**Category:** Database  
**Type:** Security  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-003  
**Description:**
Implement SSL/TLS certificate verification for database connections.

**Acceptance Criteria:**
- [ ] Enforce SSL for production environments
- [ ] Validate SSL certificates
- [ ] Support custom CA certificates
- [ ] Warn users if SSL disabled
- [ ] Test SSL connection in setup wizard

**Security Considerations:**
- CRITICAL: Never allow production connections without SSL
- Prevent man-in-the-middle attacks
- Validate certificate chain
- Reject self-signed certs in production (unless explicitly allowed)

**Technical Notes:**
```python
# PostgreSQL SSL configuration
connection_params = {
    'sslmode': 'require',  # or 'verify-ca', 'verify-full'
    'sslrootcert': '/path/to/ca-cert.pem',
    'sslcert': '/path/to/client-cert.pem',
    'sslkey': '/path/to/client-key.pem'
}

# MySQL SSL configuration
ssl_config = {
    'ssl_ca': '/path/to/ca.pem',
    'ssl_cert': '/path/to/client-cert.pem',
    'ssl_key': '/path/to/client-key.pem',
    'ssl_verify_cert': True
}
```

---

### TASK-P3-017: Rate Limiting for Database Queries
**Category:** Database  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P3-008  
**Description:**
Implement rate limiting to prevent abuse of database query feature.

**Acceptance Criteria:**
- [ ] Rate limits per plan: Starter (50/day), Pro (500/day), Team (unlimited)
- [ ] Track usage in Redis for real-time counting
- [ ] Return 429 status when limit exceeded
- [ ] Show remaining quota in API response
- [ ] Reset daily at midnight UTC

**Security Considerations:**
- Prevent automated scraping of databases
- Detect and block suspicious query patterns
- Alert on rate limit violations

**Technical Notes:**
```python
# app/core/rate_limiting.py

class DatabaseQueryRateLimiter:
    LIMITS = {
        'starter': 50,
        'pro': 500,
        'team': 9999999  # Effectively unlimited
    }
    
    async def check_limit(self, user_id: UUID, user_plan: str) -> bool:
        key = f"db_queries:{user_id}:{date.today()}"
        count = await redis.incr(key)
        
        if count == 1:
            # Set expiry to end of day
            await redis.expireat(key, tomorrow_midnight())
        
        limit = self.LIMITS.get(user_plan, 0)
        
        if count > limit:
            raise RateLimitExceeded(f"Daily limit of {limit} queries exceeded")
        
        return True
```

---

### TASK-P3-018: Database Integration Documentation
**Category:** Database  
**Type:** Frontend  
**Priority:** P2  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-013  
**Description:**
Create comprehensive documentation for database integration feature.

**Acceptance Criteria:**
- [ ] Setup guide with screenshots
- [ ] Security best practices
- [ ] SQL script to create read-only users (PostgreSQL & MySQL)
- [ ] Troubleshooting common connection issues
- [ ] Example queries and use cases
- [ ] FAQ section

**Security Considerations:**
- Emphasize importance of read-only users
- Warn against using admin credentials
- Document firewall/IP whitelisting requirements

**Technical Notes:**
```markdown
# Creating a Read-Only PostgreSQL User

```sql
-- Create user
CREATE USER happen_readonly WITH PASSWORD 'secure_password';

-- Grant connection
GRANT CONNECT ON DATABASE your_database TO happen_readonly;

-- Grant schema usage
GRANT USAGE ON SCHEMA public TO happen_readonly;

-- Grant SELECT on all tables
GRANT SELECT ON ALL TABLES IN SCHEMA public TO happen_readonly;

-- Grant SELECT on future tables
ALTER DEFAULT PRIVILEGES IN SCHEMA public 
    GRANT SELECT ON TABLES TO happen_readonly;

-- Verify (should show only SELECT)
SELECT * FROM information_schema.table_privileges 
WHERE grantee = 'happen_readonly';
```
```

---

## 2. SSH Execution (18 tasks)

### TASK-P3-019: SSH Integration Data Model
**Category:** SSH  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** None  
**Description:**
Create data model for SSH connections with support for password and key-based authentication.

**Acceptance Criteria:**
- [ ] Extend `integrations` table for SSH type
- [ ] Store: host, port, username, auth_type (password/key)
- [ ] Encrypted password storage
- [ ] Encrypted private key storage
- [ ] Create `ssh_command_logs` table
- [ ] Create `ssh_approval_requests` table

**Security Considerations:**
- Private keys must be encrypted at rest
- Support passphrase-protected keys
- Store SSH fingerprint for verification
- Track all command executions

**Technical Notes:**
```python
class SSHIntegration:
    host: str
    port: int = 22
    username: str
    auth_type: Literal['password', 'key']
    encrypted_password: Optional[str]
    encrypted_private_key: Optional[str]
    key_passphrase: Optional[str]
    host_key_fingerprint: str  # For verification
    use_sandbox: bool = True  # Execute in Docker container
    max_command_timeout: int = 60
```

---

### TASK-P3-020: SSH Key Authentication Support
**Category:** SSH  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 5 hours  
**Dependencies:** TASK-P3-019  
**Description:**
Implement SSH key-based authentication with support for various key types.

**Acceptance Criteria:**
- [ ] Support RSA, Ed25519, ECDSA keys
- [ ] Handle passphrase-protected keys
- [ ] Validate key format before saving
- [ ] Store keys encrypted with Fernet
- [ ] Generate key fingerprint for verification

**Security Considerations:**
- CRITICAL: Never log private keys
- Encrypt keys immediately upon upload
- Validate key permissions (600)
- Support only secure key types (no DSA)
- Require minimum key length (RSA: 2048 bits)

**Technical Notes:**
```python
# app/integrations/ssh/key_handler.py

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend
import paramiko

class SSHKeyHandler:
    def validate_and_store_key(self, key_content: str, passphrase: str = None) -> Dict:
        try:
            # Load key to validate
            if passphrase:
                key = paramiko.RSAKey.from_private_key_file(
                    io.StringIO(key_content),
                    password=passphrase
                )
            else:
                key = paramiko.RSAKey.from_private_key_file(
                    io.StringIO(key_content)
                )
            
            # Get fingerprint
            fingerprint = key.get_fingerprint().hex()
            
            # Encrypt key
            encrypted_key = encrypt(key_content)
            
            return {
                "encrypted_key": encrypted_key,
                "fingerprint": fingerprint,
                "key_type": key.get_name()
            }
            
        except Exception as e:
            raise ValueError(f"Invalid SSH key: {str(e)}")
```

---

### TASK-P3-021: SSH Password Authentication
**Category:** SSH  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P3-019  
**Description:**
Implement secure password-based SSH authentication.

**Acceptance Criteria:**
- [ ] Encrypt passwords with Fernet
- [ ] Support password authentication via paramiko
- [ ] Test connection before saving
- [ ] Handle authentication failures gracefully
- [ ] Recommend key-based auth over password

**Security Considerations:**
- Passwords encrypted at rest
- Never log passwords
- Implement account lockout after failed attempts
- Prefer key-based authentication

**Technical Notes:**
```python
class SSHPasswordAuth:
    def connect(self, host: str, port: int, username: str, password: str):
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        try:
            ssh.connect(
                hostname=host,
                port=port,
                username=username,
                password=decrypt(password),
                timeout=10,
                allow_agent=False,
                look_for_keys=False
            )
            return ssh
        except paramiko.AuthenticationException:
            raise ValueError("Authentication failed")
```

---

### TASK-P3-022: Command Allowlist System
**Category:** SSH  
**Type:** Security  
**Priority:** P0  
**Estimate:** 6 hours  
**Dependencies:** TASK-P3-019  
**Description:**
Implement comprehensive command allowlist/blocklist system with risk classification.

**Acceptance Criteria:**
- [ ] Define safe commands (ls, pwd, cat, grep, etc.)
- [ ] Define moderate-risk commands (mkdir, cp, mv, git)
- [ ] Define blocked commands (rm, sudo, shutdown)
- [ ] Classify commands by risk level
- [ ] Support regex patterns for complex rules
- [ ] User-configurable allowlist per integration

**Security Considerations:**
- CRITICAL: This is primary defense against dangerous commands
- Block privilege escalation (sudo, su)
- Block destructive commands (rm -rf, dd, mkfs)
- Block system modification (shutdown, reboot, iptables)
- Detect command obfuscation (base64 encoding, etc.)

**Technical Notes:**
```python
# app/integrations/ssh/command_classifier.py

class CommandClassifier:
    SAFE_COMMANDS = {
        'ls', 'pwd', 'whoami', 'date', 'echo', 'cat',
        'head', 'tail', 'wc', 'grep', 'find', 'df', 'du',
        'ps', 'top', 'uptime', 'free', 'hostname', 'which'
    }
    
    MODERATE_COMMANDS = {
        'mkdir', 'touch', 'cp', 'mv', 'chmod',
        'git', 'npm', 'pip', 'python', 'node',
        'docker ps', 'docker logs', 'docker inspect',
        'systemctl status', 'journalctl'
    }
    
    BLOCKED_COMMANDS = {
        'rm', 'rmdir', 'dd', 'mkfs',
        'sudo', 'su', 'passwd',
        'shutdown', 'reboot', 'halt', 'poweroff',
        'iptables', 'ufw', 'firewall-cmd',
        'crontab', 'at', 'systemctl enable',
        'nc', 'netcat', 'ncat',
        'curl -X POST', 'wget -O', 'chmod +x'
    }
    
    DANGEROUS_PATTERNS = [
        r'rm\s+-rf\s+/',
        r':\(\)\{.*\}',  # Fork bomb
        r'>\s*/dev/sd[a-z]',
        r'\$\(.*\)',
        r'`.*`'
    ]
    
    def classify(self, command: str) -> RiskLevel:
        base_cmd = command.split()[0]
        
        # Check blocked
        for blocked in self.BLOCKED_COMMANDS:
            if blocked in command.lower():
                return RiskLevel.DANGEROUS
        
        # Check patterns
        for pattern in self.DANGEROUS_PATTERNS:
            if re.search(pattern, command):
                return RiskLevel.DANGEROUS
        
        # Check safe
        if base_cmd in self.SAFE_COMMANDS:
            # Additional checks
            if any(char in command for char in ['>', '>>', '|', ';', '&&']):
                return RiskLevel.MODERATE
            return RiskLevel.SAFE
        
        # Check moderate
        if base_cmd in self.MODERATE_COMMANDS:
            return RiskLevel.MODERATE
        
        # Unknown = moderate
        return RiskLevel.MODERATE
```

---

### TASK-P3-023: Command Blocklist Detection
**Category:** SSH  
**Type:** Security  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-022  
**Description:**
Implement detection of dangerous command patterns and obfuscation attempts.

**Acceptance Criteria:**
- [ ] Detect command chaining (;, &&, ||)
- [ ] Detect command substitution ($(), backticks)
- [ ] Detect I/O redirection (>, >>, <)
- [ ] Detect common exploit patterns
- [ ] Block base64-encoded commands
- [ ] Maximum 3 chained commands allowed

**Security Considerations:**
- Prevent bypass through obfuscation
- Block nested command execution
- Detect URL encoding attempts
- Block heredoc syntax

**Technical Notes:**
```python
class CommandBlocklistDetector:
    def detect_dangerous_patterns(self, command: str) -> tuple[bool, str]:
        # 1. Excessive command chaining
        chain_count = command.count(';') + command.count('&&') + command.count('||')
        if chain_count > 3:
            return True, "Too many chained commands"
        
        # 2. Command substitution
        if '$(' in command or '`' in command:
            return True, "Command substitution not allowed"
        
        # 3. Heredoc
        if '<<' in command:
            return True, "Heredoc not allowed"
        
        # 4. Process substitution
        if '<(' in command or '>(' in command:
            return True, "Process substitution not allowed"
        
        # 5. Base64 encoding
        if 'base64' in command and ('decode' in command or '-d' in command):
            return True, "Base64 decoding suspicious"
        
        # 6. File overwrite attempts
        if any(pattern in command for pattern in ['> /', '> /etc', '> /bin']):
            return True, "System file modification attempted"
        
        return False, ""
```

---

### TASK-P3-024: Sandbox Execution Environment
**Category:** SSH  
**Type:** Infra  
**Priority:** P0  
**Estimate:** 8 hours  
**Dependencies:** TASK-P3-021  
**Description:**
Implement Docker-based sandbox for isolated SSH command execution.

**Acceptance Criteria:**
- [ ] Create minimal Docker image (Alpine Linux)
- [ ] Execute commands in isolated containers
- [ ] Resource limits: CPU, memory, network
- [ ] Network isolation (no internet access)
- [ ] Auto-cleanup after execution
- [ ] Mount read-only volumes only

**Security Considerations:**
- CRITICAL: Container should have NO network access
- Limit CPU to 50%, memory to 256MB
- No privileged mode
- Read-only root filesystem
- Drop all capabilities
- Run as non-root user

**Technical Notes:**
```python
# app/integrations/ssh/sandbox.py

import docker

class SSHSandbox:
    def __init__(self):
        self.client = docker.from_env()
        self.image = "alpine:latest"
    
    async def execute_in_sandbox(self, command: str, timeout: int = 60) -> Dict:
        try:
            container = self.client.containers.run(
                image=self.image,
                command=["sh", "-c", command],
                detach=True,
                
                # Resource limits
                mem_limit="256m",
                cpu_period=100000,
                cpu_quota=50000,  # 50% CPU
                
                # Security
                network_mode="none",  # No network
                read_only=True,  # Read-only root
                security_opt=["no-new-privileges"],
                cap_drop=["ALL"],
                
                # Cleanup
                remove=True,
                
                # User
                user="1000:1000"
            )
            
            # Wait with timeout
            result = container.wait(timeout=timeout)
            
            # Get logs
            stdout = container.logs(stdout=True, stderr=False).decode()
            stderr = container.logs(stdout=False, stderr=True).decode()
            
            return {
                "success": True,
                "stdout": stdout,
                "stderr": stderr,
                "exit_code": result['StatusCode'],
                "sandbox": True
            }
            
        except docker.errors.ContainerError as e:
            return {
                "success": False,
                "error": "Container execution failed"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
```

---

### TASK-P3-025: Approval Workflow - Data Model
**Category:** SSH  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P3-019  
**Description:**
Create data model for SSH command approval requests.

**Acceptance Criteria:**
- [ ] `ssh_approval_requests` table
- [ ] Fields: command, risk_level, status, expires_at
- [ ] Status: pending, approved, rejected, expired, executed
- [ ] Link to agent/chat session for context
- [ ] Auto-expire after 5 minutes

**Security Considerations:**
- Log all approval decisions
- Track who approved what command
- Store command context (what agent requested it)
- Alert on multiple rejections

**Technical Notes:**
```python
class SSHApprovalRequest(Base):
    __tablename__ = "ssh_approval_requests"
    
    id = Column(UUID, primary_key=True)
    user_id = Column(UUID, ForeignKey("users.id"))
    integration_id = Column(UUID, ForeignKey("integrations.id"))
    agent_id = Column(UUID, ForeignKey("agents.id"), nullable=True)
    session_id = Column(UUID, ForeignKey("chat_sessions.id"), nullable=True)
    
    command = Column(Text, nullable=False)
    risk_level = Column(String, nullable=False)  # safe, moderate, dangerous
    context = Column(Text)  # Why agent wants to run this
    
    status = Column(String, default="pending")
    requested_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)  # 5 minutes from requested_at
    
    approved_at = Column(DateTime)
    approved_by = Column(UUID, ForeignKey("users.id"))
    rejection_reason = Column(String)
    
    execution_result = Column(JSON)
    executed_at = Column(DateTime)
```

---

### TASK-P3-026: Approval Workflow - Backend Logic
**Category:** SSH  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 5 hours  
**Dependencies:** TASK-P3-025  
**Description:**
Implement approval workflow logic for SSH commands.

**Acceptance Criteria:**
- [ ] Create approval request when moderate/dangerous command detected
- [ ] Send notification to user (email + WebSocket)
- [ ] API endpoint to approve/reject request
- [ ] Execute command on approval
- [ ] Auto-expire and clean up old requests
- [ ] Return result to agent

**Security Considerations:**
- Timeout must be enforced
- Only command owner can approve
- Log all approval/rejection decisions
- Re-validate command after approval (prevent TOCTOU)

**Technical Notes:**
```python
# app/services/ssh_approval_service.py

class SSHApprovalService:
    APPROVAL_TIMEOUT_MINUTES = 5
    
    async def request_approval(
        self,
        command: str,
        risk_level: RiskLevel,
        user_id: UUID,
        integration_id: UUID,
        context: str = None
    ) -> UUID:
        # Create approval request
        request = SSHApprovalRequest(
            user_id=user_id,
            integration_id=integration_id,
            command=command,
            risk_level=risk_level.value,
            context=context,
            expires_at=datetime.utcnow() + timedelta(minutes=self.APPROVAL_TIMEOUT_MINUTES)
        )
        db.add(request)
        db.commit()
        
        # Send notification
        await self._notify_user(user_id, request)
        
        return request.id
    
    async def wait_for_approval(self, request_id: UUID, timeout: int = 300) -> bool:
        """Wait for approval or timeout."""
        start = time.time()
        
        while time.time() - start < timeout:
            request = db.query(SSHApprovalRequest).get(request_id)
            
            if request.status == "approved":
                return True
            elif request.status in ["rejected", "expired"]:
                return False
            
            await asyncio.sleep(2)  # Poll every 2 seconds
        
        # Timeout
        request.status = "expired"
        db.commit()
        return False
    
    async def approve_request(self, request_id: UUID, user_id: UUID) -> Dict:
        request = db.query(SSHApprovalRequest).get(request_id)
        
        # Verify ownership
        if request.user_id != user_id:
            raise PermissionError("Not authorized")
        
        # Check expiry
        if datetime.utcnow() > request.expires_at:
            request.status = "expired"
            db.commit()
            raise ValueError("Request expired")
        
        # Approve
        request.status = "approved"
        request.approved_at = datetime.utcnow()
        request.approved_by = user_id
        db.commit()
        
        # Execute command
        result = await self._execute_command(request)
        
        # Update request with result
        request.status = "executed"
        request.executed_at = datetime.utcnow()
        request.execution_result = result
        db.commit()
        
        return result
```

---

### TASK-P3-027: Approval Workflow - Frontend UI
**Category:** SSH  
**Type:** Frontend  
**Priority:** P0  
**Estimate:** 6 hours  
**Dependencies:** TASK-P3-026  
**Description:**
Create UI for users to review and approve/reject SSH commands.

**Acceptance Criteria:**
- [ ] Modal/drawer that appears when approval needed
- [ ] Show command with syntax highlighting
- [ ] Show risk level badge
- [ ] Show why agent needs to run this (context)
- [ ] Approve/Reject buttons
- [ ] Countdown timer (5 minutes)
- [ ] WebSocket connection for real-time updates

**Security Considerations:**
- Clear visual warning for dangerous commands
- Require explicit confirmation ("Type 'approve' to confirm")
- Show command history of this integration
- Option to block future commands

**Technical Notes:**
```tsx
// components/ssh/ApprovalModal.tsx

interface ApprovalRequest {
  id: string;
  command: string;
  risk_level: 'safe' | 'moderate' | 'dangerous';
  context: string;
  expires_at: string;
}

const ApprovalModal: React.FC<{ request: ApprovalRequest }> = ({ request }) => {
  const [timeLeft, setTimeLeft] = useState(300); // 5 minutes
  const [confirmText, setConfirmText] = useState('');
  
  const riskColor = {
    safe: 'green',
    moderate: 'yellow',
    dangerous: 'red'
  };
  
  return (
    <Modal open onClose={() => {}}>
      <ModalHeader>
        <Icon name="alert-triangle" />
        SSH Command Approval Required
        <Timer>{formatTime(timeLeft)}</Timer>
      </ModalHeader>
      
      <ModalBody>
        <RiskBadge color={riskColor[request.risk_level]}>
          {request.risk_level.toUpperCase()} RISK
        </RiskBadge>
        
        <Section>
          <Label>Command to execute:</Label>
          <CodeBlock language="bash">{request.command}</CodeBlock>
        </Section>
        
        <Section>
          <Label>Why this command is needed:</Label>
          <Text>{request.context || 'No context provided'}</Text>
        </Section>
        
        {request.risk_level === 'dangerous' && (
          <Warning>
            ⚠️ This command could potentially harm your system.
            Type "APPROVE" to confirm you understand the risk.
          </Warning>
        )}
        
        {request.risk_level === 'dangerous' && (
          <Input
            value={confirmText}
            onChange={e => setConfirmText(e.target.value)}
            placeholder="Type APPROVE"
          />
        )}
      </ModalBody>
      
      <ModalFooter>
        <Button
          variant="danger"
          onClick={() => rejectRequest(request.id)}
        >
          Reject
        </Button>
        <Button
          variant="primary"
          onClick={() => approveRequest(request.id)}
          disabled={request.risk_level === 'dangerous' && confirmText !== 'APPROVE'}
        >
          Approve & Execute
        </Button>
      </ModalFooter>
    </Modal>
  );
};
```

---

### TASK-P3-028: SSH Execution Service
**Category:** SSH  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 6 hours  
**Dependencies:** TASK-P3-024  
**Description:**
Implement core SSH command execution service with all security controls.

**Acceptance Criteria:**
- [ ] Connect via SSH (password or key)
- [ ] Execute command with timeout
- [ ] Capture stdout and stderr
- [ ] Handle connection failures
- [ ] Choose between direct execution and sandbox
- [ ] Rate limiting per integration

**Security Considerations:**
- Apply all command validation before execution
- Use sandbox by default
- Timeout enforcement (60 seconds)
- Output size limits (1MB)
- Connection pooling with max sessions

**Technical Notes:**
```python
# app/integrations/ssh/executor.py

class SSHExecutor:
    MAX_OUTPUT_SIZE = 1024 * 1024  # 1 MB
    EXECUTION_TIMEOUT = 60
    
    def __init__(self, integration: Integration):
        self.config = json.loads(decrypt(integration.config))
        self.use_sandbox = self.config.get('use_sandbox', True)
    
    async def execute(self, command: str, approved: bool = False) -> Dict:
        # 1. Classify command
        classifier = CommandClassifier()
        risk_level = classifier.classify(command)
        
        # 2. Check if blocked
        if risk_level == RiskLevel.DANGEROUS:
            return {
                "success": False,
                "error": "Command blocked for security reasons"
            }
        
        # 3. Check if approval required
        if risk_level == RiskLevel.MODERATE and not approved:
            return {
                "success": False,
                "approval_required": True,
                "risk_level": risk_level.value
            }
        
        # 4. Execute (sandbox or direct)
        if self.use_sandbox:
            result = await self._execute_sandbox(command)
        else:
            result = await self._execute_direct(command)
        
        return result
    
    async def _execute_direct(self, command: str) -> Dict:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        try:
            # Connect
            ssh.connect(
                hostname=self.config['host'],
                port=self.config['port'],
                username=self.config['username'],
                password=self.config.get('password'),
                key_filename=self._write_temp_key() if self.config.get('private_key') else None,
                timeout=10
            )
            
            # Execute
            stdin, stdout, stderr = ssh.exec_command(
                command,
                timeout=self.EXECUTION_TIMEOUT
            )
            
            # Read output (limited)
            stdout_data = stdout.read(self.MAX_OUTPUT_SIZE).decode('utf-8', errors='replace')
            stderr_data = stderr.read(self.MAX_OUTPUT_SIZE).decode('utf-8', errors='replace')
            exit_code = stdout.channel.recv_exit_status()
            
            return {
                "success": True,
                "stdout": stdout_data,
                "stderr": stderr_data,
                "exit_code": exit_code,
                "truncated": len(stdout_data) >= self.MAX_OUTPUT_SIZE
            }
            
        except socket.timeout:
            return {"success": False, "error": "Command timeout"}
        except Exception as e:
            logger.error(f"SSH execution error: {e}")
            return {"success": False, "error": "Execution failed"}
        finally:
            ssh.close()
```

---

### TASK-P3-029: SSH Tool for Agents
**Category:** SSH  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-028  
**Description:**
Implement `ssh_execute` tool that agents can use to run commands.

**Acceptance Criteria:**
- [ ] Tool definition with parameters: integration_id, command
- [ ] Request approval for moderate-risk commands
- [ ] Wait for approval or timeout
- [ ] Execute command and return output
- [ ] Include execution time and exit code

**Security Considerations:**
- Tool should explain why command is needed (context)
- Never auto-approve dangerous commands
- Log all tool calls

**Technical Notes:**
```python
# app/tools/integration/ssh_execute.py

TOOL_DEFINITION = {
    "name": "ssh_execute",
    "description": "Execute a command on a remote server via SSH. IMPORTANT: Always explain WHY you need to run this command before requesting execution.",
    "parameters": {
        "integration_id": {
            "type": "string",
            "description": "ID of the SSH integration"
        },
        "command": {
            "type": "string",
            "description": "Shell command to execute"
        },
        "context": {
            "type": "string",
            "description": "Explanation of why this command is needed (required)"
        }
    },
    "required": ["integration_id", "command", "context"]
}

async def execute_ssh_command(
    integration_id: str,
    command: str,
    context: str,
    user_id: UUID
) -> Dict:
    # Verify ownership
    integration = verify_integration_ownership(integration_id, user_id)
    
    # Check permission
    if not has_permission(user, Permission.USE_SSH_INTEGRATION):
        return {"error": "Requires Pro plan"}
    
    # Execute
    executor = SSHExecutor(integration)
    result = await executor.execute(command)
    
    # If approval required
    if result.get('approval_required'):
        approval_service = SSHApprovalService()
        request_id = await approval_service.request_approval(
            command=command,
            risk_level=RiskLevel.MODERATE,
            user_id=user_id,
            integration_id=integration_id,
            context=context
        )
        
        # Wait for approval (5 minutes)
        approved = await approval_service.wait_for_approval(request_id)
        
        if approved:
            # Execute again with approval
            result = await executor.execute(command, approved=True)
        else:
            result = {"success": False, "error": "User rejected or timeout"}
    
    # Log
    log_ssh_execution(user_id, integration_id, command, result)
    
    return result
```

---

### TASK-P3-030: SSH Command Audit Logging
**Category:** SSH  
**Type:** Security  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-028  
**Description:**
Implement comprehensive audit logging for all SSH command executions.

**Acceptance Criteria:**
- [ ] Create `ssh_command_audit_logs` table
- [ ] Log: user_id, integration_id, command, output, exit_code, duration
- [ ] Log approval status (auto/manual)
- [ ] API endpoint to view command history
- [ ] Retention: 90 days
- [ ] Export logs to CSV

**Security Considerations:**
- CRITICAL: Log every command attempt
- Include full output for forensics
- Alert on patterns: multiple failures, blocked commands
- Immutable logs (no deletion except retention policy)

**Technical Notes:**
```python
class SSHCommandAuditLog(Base):
    __tablename__ = "ssh_command_audit_logs"
    
    id = Column(UUID, primary_key=True)
    user_id = Column(UUID, ForeignKey("users.id"))
    integration_id = Column(UUID, ForeignKey("integrations.id"))
    agent_id = Column(UUID, ForeignKey("agents.id"), nullable=True)
    
    command = Column(Text, nullable=False)
    risk_level = Column(String, nullable=False)
    approval_required = Column(Boolean)
    approved = Column(Boolean)
    approval_request_id = Column(UUID, nullable=True)
    
    success = Column(Boolean)
    stdout = Column(Text)
    stderr = Column(Text)
    exit_code = Column(Integer)
    duration_ms = Column(Integer)
    
    executed_at = Column(DateTime, default=datetime.utcnow)
    ip_address = Column(String)
    
    __table_args__ = (
        Index('idx_user_executed', 'user_id', 'executed_at'),
        Index('idx_integration_executed', 'integration_id', 'executed_at'),
    )
```

---

### TASK-P3-031: Emergency Kill Switch
**Category:** SSH  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P3-028  
**Description:**
Implement emergency kill switch to stop running SSH commands and disable integration.

**Acceptance Criteria:**
- [ ] API endpoint: `POST /api/integrations/{id}/emergency-stop`
- [ ] Kill all active SSH connections for integration
- [ ] Disable integration immediately
- [ ] Cancel pending approval requests
- [ ] Send notification to user
- [ ] Log emergency stop event

**Security Considerations:**
- CRITICAL: Must work even if system under attack
- Accessible via UI and API
- Requires user confirmation
- Cannot be undone for 1 hour (cooldown period)

**Technical Notes:**
```python
# app/api/v1/integrations.py

@router.post("/integrations/{integration_id}/emergency-stop")
async def emergency_stop_ssh(
    integration_id: UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    integration = verify_integration_ownership(integration_id, user.id, db)
    
    if integration.type != IntegrationType.SSH:
        raise HTTPException(400, "Only SSH integrations can be emergency stopped")
    
    # 1. Kill active connections
    active_sessions = get_active_ssh_sessions(integration_id)
    for session in active_sessions:
        session.close()
    
    # 2. Cancel pending approvals
    db.query(SSHApprovalRequest).filter(
        SSHApprovalRequest.integration_id == integration_id,
        SSHApprovalRequest.status == "pending"
    ).update({"status": "cancelled"})
    
    # 3. Disable integration
    integration.status = IntegrationStatus.DISABLED
    integration.disabled_until = datetime.utcnow() + timedelta(hours=1)
    
    # 4. Log event
    log_emergency_stop(user.id, integration_id)
    
    # 5. Notify user
    send_notification(user.id, "SSH integration emergency stopped")
    
    db.commit()
    
    return {"success": True, "message": "Integration stopped and disabled for 1 hour"}
```

---

### TASK-P3-032: Frontend SSH Connection Setup
**Category:** SSH  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 5 hours  
**Dependencies:** TASK-P3-020  
**Description:**
Create UI to configure SSH connections with password or key authentication.

**Acceptance Criteria:**
- [ ] Form with: host, port, username
- [ ] Toggle between password and SSH key auth
- [ ] File upload for private key
- [ ] Passphrase input for encrypted keys
- [ ] Test connection button
- [ ] Security warnings and recommendations

**Security Considerations:**
- Warn if using password instead of key
- Show security best practices
- Validate key format on upload
- Don't display key after saving (one-time view)

**Technical Notes:**
```tsx
// components/integrations/SSHSetupForm.tsx

const SSHSetupForm = () => {
  const [authType, setAuthType] = useState<'password' | 'key'>('key');
  const [keyFile, setKeyFile] = useState<File | null>(null);
  
  return (
    <Form>
      <FormField label="Host">
        <Input name="host" placeholder="example.com" required />
      </FormField>
      
      <FormField label="Port">
        <Input name="port" type="number" defaultValue={22} required />
      </FormField>
      
      <FormField label="Username">
        <Input name="username" placeholder="ubuntu" required />
      </FormField>
      
      <FormField label="Authentication Method">
        <RadioGroup value={authType} onChange={setAuthType}>
          <Radio value="key">SSH Key (Recommended)</Radio>
          <Radio value="password">Password</Radio>
        </RadioGroup>
      </FormField>
      
      {authType === 'key' ? (
        <>
          <FormField label="Private Key">
            <FileUpload
              accept=".pem,.key"
              onChange={setKeyFile}
              help="Upload your private key file (id_rsa, id_ed25519, etc.)"
            />
          </FormField>
          
          <FormField label="Passphrase (if key is encrypted)">
            <Input type="password" name="passphrase" />
          </FormField>
        </>
      ) : (
        <>
          <Alert variant="warning">
            Password authentication is less secure than SSH keys.
            Consider using key-based authentication.
          </Alert>
          
          <FormField label="Password">
            <Input type="password" name="password" required />
          </FormField>
        </>
      )}
      
      <FormField label="Security Options">
        <Checkbox name="use_sandbox" defaultChecked>
          Execute commands in sandbox (recommended)
        </Checkbox>
      </FormField>
      
      <Button onClick={testConnection}>Test Connection</Button>
      <Button type="submit" variant="primary">Save</Button>
    </Form>
  );
};
```

---

### TASK-P3-033: SSH Command History UI
**Category:** SSH  
**Type:** Frontend  
**Priority:** P2  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-030  
**Description:**
Create UI to view SSH command execution history and audit logs.

**Acceptance Criteria:**
- [ ] Table showing recent commands
- [ ] Columns: timestamp, command, status, exit code, duration
- [ ] Filter by: success/failure, date range
- [ ] View command output (stdout/stderr)
- [ ] Export to CSV
- [ ] Syntax highlighting

**Security Considerations:**
- Only show user's own commands
- Highlight failed/rejected commands
- Show approval status

**Technical Notes:**
```tsx
// components/ssh/CommandHistory.tsx

<DataTable
  columns={[
    { key: 'executed_at', label: 'Time', render: formatDateTime },
    { key: 'command', label: 'Command', render: (cmd) => <Code>{cmd}</Code> },
    { key: 'approved', label: 'Approval', render: (a) => a ? '✅' : '⏭️' },
    { key: 'success', label: 'Status', render: (s) => s ? '✅ Success' : '❌ Failed' },
    { key: 'exit_code', label: 'Exit Code' },
    { key: 'duration_ms', label: 'Duration', render: (d) => `${d}ms` },
    { key: 'actions', label: '', render: (_, row) => <ViewOutputButton row={row} /> }
  ]}
  data={commandHistory}
  filters={['success', 'date']}
  exportable
/>
```

---

### TASK-P3-034: DevOps Assistant Agent Template
**Category:** SSH  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 3 hours  
**Dependencies:** TASK-P3-029  
**Description:**
Create "DevOps Assistant" pre-built agent specialized for server management.

**Acceptance Criteria:**
- [ ] System prompt for DevOps tasks
- [ ] Tools: ssh_execute
- [ ] Example use cases in description
- [ ] Icon: 🖥️
- [ ] Category: DevOps & Infrastructure

**Security Considerations:**
- Emphasize approval workflow in prompt
- Remind to always provide context
- Include safety guidelines

**Technical Notes:**
```python
DEVOPS_ASSISTANT_TEMPLATE = {
    "template_id": "devops_assistant",
    "name": "DevOps Assistant",
    "avatar": "🖥️",
    "description": "Manage your servers and automate DevOps tasks. I can help you check logs, monitor services, deploy code, and more.",
    "system_prompt": """You are a helpful DevOps assistant with SSH access to servers.

You can execute commands using the ssh_execute tool. IMPORTANT SAFETY RULES:

1. **Always explain WHY** you need to run a command before requesting execution
2. **Never run destructive commands** like rm -rf, dd, or system shutdown
3. **Request approval** - the user must approve moderate-risk commands
4. **Check before changing** - use read-only commands (ps, ls, cat) to understand state first
5. **Prefer safe commands** - use systemctl status instead of systemctl restart

When helping with tasks:
- Check logs before making changes
- Verify services are running as expected
- Use git status before git pull
- Always provide context about what you're doing

Common safe commands:
- Check logs: tail -f /var/log/syslog, journalctl -u nginx
- Check services: systemctl status nginx, docker ps
- Check system: df -h, free -m, top
- Check code: git status, git log

When you need to make changes, explain:
1. What you're going to do
2. Why it's necessary
3. What the expected outcome is

Then request the command and wait for user approval.""",
    "default_tools": ["ssh_execute"],
    "category": "devops"
}
```

---

### TASK-P3-035: Output Streaming for Long Commands
**Category:** SSH  
**Type:** Backend  
**Priority:** P2  
**Estimate:** 5 hours  
**Dependencies:** TASK-P3-028  
**Description:**
Implement real-time output streaming for long-running SSH commands.

**Acceptance Criteria:**
- [ ] Stream stdout/stderr as command executes
- [ ] Use WebSocket or SSE for streaming
- [ ] Update frontend in real-time
- [ ] Handle connection interruptions
- [ ] Cancel command if client disconnects

**Security Considerations:**
- Limit streaming duration (max 5 minutes)
- Rate limit stream updates
- Authenticate WebSocket connections

**Technical Notes:**
```python
# app/integrations/ssh/streaming.py

class SSHStreamingExecutor:
    async def execute_streaming(self, command: str, websocket: WebSocket):
        ssh = self._connect()
        
        try:
            stdin, stdout, stderr = ssh.exec_command(command, get_pty=True)
            
            # Stream stdout
            while not stdout.channel.exit_status_ready():
                if stdout.channel.recv_ready():
                    data = stdout.channel.recv(1024).decode('utf-8', errors='replace')
                    await websocket.send_json({
                        "type": "stdout",
                        "data": data
                    })
                await asyncio.sleep(0.1)
            
            # Final output
            remaining = stdout.read().decode('utf-8', errors='replace')
            if remaining:
                await websocket.send_json({
                    "type": "stdout",
                    "data": remaining
                })
            
            # Send exit code
            exit_code = stdout.channel.recv_exit_status()
            await websocket.send_json({
                "type": "done",
                "exit_code": exit_code
            })
            
        finally:
            ssh.close()
```

---

### TASK-P3-036: SSH Security Monitoring
**Category:** SSH  
**Type:** Security  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-030  
**Description:**
Implement monitoring and alerting for suspicious SSH activity.

**Acceptance Criteria:**
- [ ] Detect patterns: multiple failures, blocked commands
- [ ] Alert on dangerous command attempts
- [ ] Track unusual execution times
- [ ] Detect brute force approval attempts
- [ ] Email alerts to admins

**Security Considerations:**
- Alert on any DANGEROUS command attempt
- Alert on >5 failed commands in 10 minutes
- Alert on >10 rejected approvals per day
- Track commands that timeout (potential DoS)

**Technical Notes:**
```python
# app/services/ssh_monitoring.py

class SSHSecurityMonitoring:
    async def check_suspicious_activity(self, user_id: UUID):
        # 1. Check failed commands
        recent_failures = db.query(SSHCommandAuditLog).filter(
            SSHCommandAuditLog.user_id == user_id,
            SSHCommandAuditLog.success == False,
            SSHCommandAuditLog.executed_at > datetime.utcnow() - timedelta(minutes=10)
        ).count()
        
        if recent_failures > 5:
            send_alert(f"User {user_id} has {recent_failures} failed SSH commands in 10 minutes")
        
        # 2. Check blocked commands
        blocked_attempts = db.query(SSHCommandAuditLog).filter(
            SSHCommandAuditLog.user_id == user_id,
            SSHCommandAuditLog.risk_level == 'dangerous',
            SSHCommandAuditLog.executed_at > datetime.utcnow() - timedelta(hours=1)
        ).count()
        
        if blocked_attempts > 0:
            send_alert(f"User {user_id} attempted DANGEROUS SSH command")
        
        # 3. Check approval rejections
        rejections_today = db.query(SSHApprovalRequest).filter(
            SSHApprovalRequest.user_id == user_id,
            SSHApprovalRequest.status == 'rejected',
            SSHApprovalRequest.requested_at > datetime.utcnow() - timedelta(days=1)
        ).count()
        
        if rejections_today > 10:
            send_alert(f"User {user_id} has {rejections_today} rejected approvals today")
```

---

### TASK-P3-037: SSH Documentation & Best Practices
**Category:** SSH  
**Type:** Frontend  
**Priority:** P2  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-032  
**Description:**
Create comprehensive documentation for SSH integration feature.

**Acceptance Criteria:**
- [ ] Setup guide with screenshots
- [ ] Security best practices
- [ ] SSH key generation tutorial
- [ ] Example use cases
- [ ] Troubleshooting guide
- [ ] FAQ

**Security Considerations:**
- Emphasize read-only when possible
- Recommend dedicated user with limited permissions
- Warn about security risks
- Document approval workflow

**Technical Notes:**
```markdown
# SSH Integration - Best Practices

## Security Recommendations

1. **Use SSH Keys**: Prefer key-based authentication over passwords
2. **Dedicated User**: Create a specific user for AgentForge with limited permissions
3. **Sandbox Mode**: Always enable sandbox execution for untrusted commands
4. **Approval Workflow**: Review every command before execution
5. **Audit Logs**: Regularly review SSH command history

## Creating a Limited SSH User

```bash
# Create user
sudo useradd -m -s /bin/bash happen_agent

# Set strong password (if using password auth)
sudo passwd happen_agent

# Grant limited sudo (optional, for specific commands only)
echo "happen_agent ALL=(ALL) NOPASSWD: /usr/bin/systemctl status" | sudo tee /etc/sudoers.d/happen_agent

# Or use SSH key (recommended)
sudo mkdir /home/happen_agent/.ssh
sudo chmod 700 /home/happen_agent/.ssh
echo "your-public-key-here" | sudo tee /home/happen_agent/.ssh/authorized_keys
sudo chmod 600 /home/happen_agent/.ssh/authorized_keys
sudo chown -R happen_agent:happen_agent /home/happen_agent/.ssh
```
```

---

## 3. Team Workspaces (15 tasks)

### TASK-P3-038: Team Workspace Data Model
**Category:** Teams  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** None  
**Description:**
Extend workspace model to support team members with role-based access.

**Acceptance Criteria:**
- [ ] Create `teams` table
- [ ] Create `team_members` table with roles
- [ ] Create `team_invitations` table
- [ ] Roles: owner, admin, member, viewer
- [ ] Link workspaces to teams
- [ ] Migration scripts

**Security Considerations:**
- Enforce role hierarchy (owner > admin > member > viewer)
- Only one owner per team
- Owner cannot leave team (must transfer ownership)
- Validate email addresses for invitations

**Technical Notes:**
```python
# app/models/team.py

class Team(Base):
    __tablename__ = "teams"
    
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    owner_id = Column(UUID, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    owner = relationship("User")
    members = relationship("TeamMember", back_populates="team")
    workspaces = relationship("Workspace", back_populates="team")

class TeamRole(str, enum.Enum):
    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"
    VIEWER = "viewer"

class TeamMember(Base):
    __tablename__ = "team_members"
    
    team_id = Column(UUID, ForeignKey("teams.id"), primary_key=True)
    user_id = Column(UUID, ForeignKey("users.id"), primary_key=True)
    role = Column(Enum(TeamRole), nullable=False)
    joined_at = Column(DateTime, default=datetime.utcnow)
    
    team = relationship("Team", back_populates="members")
    user = relationship("User")

class TeamInvitation(Base):
    __tablename__ = "team_invitations"
    
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    team_id = Column(UUID, ForeignKey("teams.id"))
    email = Column(String, nullable=False)
    role = Column(Enum(TeamRole), nullable=False)
    invited_by = Column(UUID, ForeignKey("users.id"))
    token = Column(String, unique=True, nullable=False)
    status = Column(String, default="pending")  # pending, accepted, expired
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)  # 7 days
    
    team = relationship("Team")
```

---

### TASK-P3-039: Team CRUD API
**Category:** Teams  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-038  
**Description:**
Create API endpoints for team management.

**Acceptance Criteria:**
- [ ] `POST /api/teams` - Create team
- [ ] `GET /api/teams` - List user's teams
- [ ] `GET /api/teams/:id` - Get team details
- [ ] `PATCH /api/teams/:id` - Update team
- [ ] `DELETE /api/teams/:id` - Delete team (owner only)
- [ ] Authorization checks

**Security Considerations:**
- Only Team plan users can create teams
- Limit: 1 team per user (can be changed)
- Verify ownership before modifications
- Cascade delete all team data

**Technical Notes:**
```python
@router.post("/teams")
async def create_team(
    data: TeamCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check plan
    if user.plan != UserPlan.TEAM:
        raise HTTPException(403, "Requires Team plan")
    
    # Check limit
    existing_teams = db.query(Team).filter(Team.owner_id == user.id).count()
    if existing_teams >= 1:
        raise HTTPException(400, "Team limit reached")
    
    # Create team
    team = Team(
        name=data.name,
        owner_id=user.id
    )
    db.add(team)
    
    # Add owner as member
    member = TeamMember(
        team_id=team.id,
        user_id=user.id,
        role=TeamRole.OWNER
    )
    db.add(member)
    
    db.commit()
    return team
```

---

### TASK-P3-040: Team Invitation System - Backend
**Category:** Teams  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 5 hours  
**Dependencies:** TASK-P3-039  
**Description:**
Implement email invitation system for team members.

**Acceptance Criteria:**
- [ ] `POST /api/teams/:id/invite` - Send invitation
- [ ] Generate unique token for each invitation
- [ ] Send email with invitation link
- [ ] `POST /api/teams/invitations/:token/accept` - Accept invitation
- [ ] `POST /api/teams/invitations/:token/decline` - Decline invitation
- [ ] Expire invitations after 7 days

**Security Considerations:**
- Use cryptographically secure tokens
- Verify inviter has permission (admin or owner)
- Validate email format
- Rate limit invitations (10 per day per team)
- Check if user already exists before inviting

**Technical Notes:**
```python
# app/services/team_invitation_service.py

class TeamInvitationService:
    INVITATION_EXPIRY_DAYS = 7
    
    async def send_invitation(
        self,
        team_id: UUID,
        email: str,
        role: TeamRole,
        invited_by: UUID,
        db: Session
    ) -> TeamInvitation:
        # Verify inviter permission
        inviter_role = self._get_member_role(team_id, invited_by, db)
        if inviter_role not in [TeamRole.OWNER, TeamRole.ADMIN]:
            raise PermissionError("Only owners and admins can invite")
        
        # Check if already a member
        existing = db.query(TeamMember).join(User).filter(
            TeamMember.team_id == team_id,
            User.email == email
        ).first()
        
        if existing:
            raise ValueError("User already a member")
        
        # Check existing pending invitation
        pending = db.query(TeamInvitation).filter(
            TeamInvitation.team_id == team_id,
            TeamInvitation.email == email,
            TeamInvitation.status == "pending"
        ).first()
        
        if pending:
            # Resend existing invitation
            await self._send_invitation_email(pending)
            return pending
        
        # Create invitation
        token = secrets.token_urlsafe(32)
        invitation = TeamInvitation(
            team_id=team_id,
            email=email,
            role=role,
            invited_by=invited_by,
            token=token,
            expires_at=datetime.utcnow() + timedelta(days=self.INVITATION_EXPIRY_DAYS)
        )
        db.add(invitation)
        db.commit()
        
        # Send email
        await self._send_invitation_email(invitation)
        
        return invitation
    
    async def accept_invitation(self, token: str, user_id: UUID, db: Session):
        invitation = db.query(TeamInvitation).filter(
            TeamInvitation.token == token,
            TeamInvitation.status == "pending"
        ).first()
        
        if not invitation:
            raise ValueError("Invalid or expired invitation")
        
        if datetime.utcnow() > invitation.expires_at:
            invitation.status = "expired"
            db.commit()
            raise ValueError("Invitation expired")
        
        # Verify email matches
        user = db.query(User).get(user_id)
        if user.email != invitation.email:
            raise ValueError("Email mismatch")
        
        # Add to team
        member = TeamMember(
            team_id=invitation.team_id,
            user_id=user_id,
            role=invitation.role
        )
        db.add(member)
        
        invitation.status = "accepted"
        db.commit()
        
        return member
```

---

### TASK-P3-041: Role-Based Access Control (RBAC)
**Category:** Teams  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 6 hours  
**Dependencies:** TASK-P3-038  
**Description:**
Implement comprehensive RBAC for workspace resources based on team roles.

**Acceptance Criteria:**
- [ ] Define permissions for each role
- [ ] Middleware to check team membership and role
- [ ] Apply RBAC to all workspace endpoints
- [ ] Return 403 if unauthorized
- [ ] Cache role checks for performance

**Security Considerations:**
- CRITICAL: All workspace operations must check permissions
- Prevent privilege escalation
- Log permission denials for audit
- Default to most restrictive permissions

**Technical Notes:**
```python
# app/core/rbac.py

class Permission(enum.Enum):
    # Workspace
    VIEW_WORKSPACE = "view_workspace"
    CREATE_FOLDER = "create_folder"
    DELETE_FOLDER = "delete_folder"
    UPLOAD_FILE = "upload_file"
    DELETE_FILE = "delete_file"
    
    # Agents
    VIEW_AGENTS = "view_agents"
    CREATE_AGENT = "create_agent"
    EDIT_AGENT = "edit_agent"
    DELETE_AGENT = "delete_agent"
    
    # Integrations
    VIEW_INTEGRATIONS = "view_integrations"
    CREATE_INTEGRATION = "create_integration"
    DELETE_INTEGRATION = "delete_integration"
    
    # Team management
    INVITE_MEMBER = "invite_member"
    REMOVE_MEMBER = "remove_member"
    CHANGE_ROLE = "change_role"

ROLE_PERMISSIONS = {
    TeamRole.VIEWER: {
        Permission.VIEW_WORKSPACE,
        Permission.VIEW_AGENTS,
        Permission.VIEW_INTEGRATIONS
    },
    TeamRole.MEMBER: {
        Permission.VIEW_WORKSPACE,
        Permission.CREATE_FOLDER,
        Permission.UPLOAD_FILE,
        Permission.VIEW_AGENTS,
        Permission.CREATE_AGENT,
        Permission.EDIT_AGENT,
        Permission.VIEW_INTEGRATIONS
    },
    TeamRole.ADMIN: {
        Permission.VIEW_WORKSPACE,
        Permission.CREATE_FOLDER,
        Permission.DELETE_FOLDER,
        Permission.UPLOAD_FILE,
        Permission.DELETE_FILE,
        Permission.VIEW_AGENTS,
        Permission.CREATE_AGENT,
        Permission.EDIT_AGENT,
        Permission.DELETE_AGENT,
        Permission.VIEW_INTEGRATIONS,
        Permission.CREATE_INTEGRATION,
        Permission.DELETE_INTEGRATION,
        Permission.INVITE_MEMBER,
        Permission.REMOVE_MEMBER
    },
    TeamRole.OWNER: {perm for perm in Permission}  # All permissions
}

def has_team_permission(
    workspace_id: UUID,
    user_id: UUID,
    permission: Permission,
    db: Session
) -> bool:
    # Get workspace's team
    workspace = db.query(Workspace).get(workspace_id)
    if not workspace.team_id:
        # Personal workspace - owner has all permissions
        return workspace.user_id == user_id
    
    # Get user's role in team
    member = db.query(TeamMember).filter(
        TeamMember.team_id == workspace.team_id,
        TeamMember.user_id == user_id
    ).first()
    
    if not member:
        return False  # Not a team member
    
    return permission in ROLE_PERMISSIONS[member.role]

# Dependency for endpoints
def require_team_permission(permission: Permission):
    async def checker(
        workspace_id: UUID,
        user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ):
        if not has_team_permission(workspace_id, user.id, permission, db):
            raise HTTPException(403, "Insufficient permissions")
        return user
    return checker
```

---

### TASK-P3-042: Team Member Management API
**Category:** Teams  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-041  
**Description:**
Create API endpoints to manage team members (list, update role, remove).

**Acceptance Criteria:**
- [ ] `GET /api/teams/:id/members` - List members
- [ ] `PATCH /api/teams/:id/members/:user_id` - Update member role
- [ ] `DELETE /api/teams/:id/members/:user_id` - Remove member
- [ ] Authorization: Only admin/owner can modify
- [ ] Owner cannot be removed
- [ ] Cannot change owner role (must transfer ownership separately)

**Security Considerations:**
- Verify modifier has permission
- Owner role is protected
- Log all member changes
- Notify members when role changes

**Technical Notes:**
```python
@router.patch("/teams/{team_id}/members/{user_id}")
async def update_member_role(
    team_id: UUID,
    user_id: UUID,
    data: MemberRoleUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify permission
    current_role = get_member_role(team_id, current_user.id, db)
    if current_role not in [TeamRole.OWNER, TeamRole.ADMIN]:
        raise HTTPException(403, "Insufficient permissions")
    
    # Get target member
    member = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == user_id
    ).first()
    
    if not member:
        raise HTTPException(404, "Member not found")
    
    # Cannot change owner role
    if member.role == TeamRole.OWNER:
        raise HTTPException(400, "Cannot change owner role. Transfer ownership first.")
    
    # Admins cannot promote to owner
    if data.role == TeamRole.OWNER and current_role != TeamRole.OWNER:
        raise HTTPException(403, "Only owner can promote to owner")
    
    # Update role
    member.role = data.role
    db.commit()
    
    # Log change
    log_team_member_change(team_id, user_id, "role_updated", data.role)
    
    return member
```

---

### TASK-P3-043: Shared Workspace Access
**Category:** Teams  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-041  
**Description:**
Modify workspace access logic to support team members.

**Acceptance Criteria:**
- [ ] Team members can access team workspaces
- [ ] Personal workspaces remain private
- [ ] Apply RBAC to all workspace operations
- [ ] Show team indicator in workspace list
- [ ] Filter workspaces by personal/team

**Security Considerations:**
- Never leak personal workspaces to team members
- Verify team membership before granting access
- Apply role-based filtering (viewers can't see everything)

**Technical Notes:**
```python
def get_accessible_workspaces(user_id: UUID, db: Session) -> List[Workspace]:
    # Personal workspaces
    personal = db.query(Workspace).filter(
        Workspace.user_id == user_id,
        Workspace.team_id == None
    ).all()
    
    # Team workspaces
    team_memberships = db.query(TeamMember).filter(
        TeamMember.user_id == user_id
    ).all()
    
    team_workspace_ids = []
    for membership in team_memberships:
        workspaces = db.query(Workspace).filter(
            Workspace.team_id == membership.team_id
        ).all()
        team_workspace_ids.extend(workspaces)
    
    return personal + team_workspace_ids
```

---

### TASK-P3-044: Team Billing Integration
**Category:** Teams  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 6 hours  
**Dependencies:** TASK-P3-038  
**Description:**
Extend Stripe integration for team plans with per-seat billing.

**Acceptance Criteria:**
- [ ] Charge per team member (seat-based pricing)
- [ ] Update subscription quantity when members added/removed
- [ ] Prorate charges for mid-cycle changes
- [ ] Only team owner manages billing
- [ ] Show current seat count and charges

**Security Considerations:**
- Only owner can access billing
- Validate seat count matches actual members
- Prevent billing fraud (adding/removing rapidly)

**Technical Notes:**
```python
# app/services/team_billing_service.py

class TeamBillingService:
    PRICE_PER_SEAT = 3999  # ₹3999 per seat per month
    
    async def update_subscription_seats(self, team_id: UUID):
        team = db.query(Team).get(team_id)
        
        # Count active members
        member_count = db.query(TeamMember).filter(
            TeamMember.team_id == team_id
        ).count()
        
        # Get Stripe subscription
        owner = db.query(User).get(team.owner_id)
        subscription = stripe.Subscription.retrieve(owner.stripe_subscription_id)
        
        # Update quantity
        stripe.Subscription.modify(
            subscription.id,
            items=[{
                'id': subscription['items']['data'][0].id,
                'quantity': member_count
            }],
            proration_behavior='create_prorations'
        )
        
        logger.info(f"Updated team {team_id} subscription to {member_count} seats")
    
    async def on_member_added(self, team_id: UUID, user_id: UUID):
        await self.update_subscription_seats(team_id)
    
    async def on_member_removed(self, team_id: UUID, user_id: UUID):
        await self.update_subscription_seats(team_id)
```

---

### TASK-P3-045: Team Activity Audit Log
**Category:** Teams  
**Type:** Backend  
**Priority:** P2  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-041  
**Description:**
Implement audit logging for team activities.

**Acceptance Criteria:**
- [ ] Create `team_activity_logs` table
- [ ] Log: member added/removed, role changed, workspace created/deleted
- [ ] API to view activity log
- [ ] Filter by: actor, action type, date range
- [ ] Retention: 1 year

**Security Considerations:**
- Immutable logs
- Include IP address and user agent
- Only admins/owners can view logs

**Technical Notes:**
```python
class TeamActivityLog(Base):
    __tablename__ = "team_activity_logs"
    
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    team_id = Column(UUID, ForeignKey("teams.id"))
    actor_id = Column(UUID, ForeignKey("users.id"))  # Who performed action
    action = Column(String, nullable=False)  # member_added, role_changed, etc.
    target_id = Column(UUID)  # User/workspace/resource affected
    metadata = Column(JSON)  # Additional details
    ip_address = Column(String)
    user_agent = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    team = relationship("Team")
    actor = relationship("User", foreign_keys=[actor_id])
```

---

### TASK-P3-046: Frontend Team Management UI
**Category:** Teams  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 6 hours  
**Dependencies:** TASK-P3-042  
**Description:**
Create UI for team management (members, invitations, settings).

**Acceptance Criteria:**
- [ ] Team members page with list
- [ ] Invite member button and form
- [ ] Role dropdown for each member
- [ ] Remove member button
- [ ] Pending invitations list
- [ ] Team settings page

**Security Considerations:**
- Show role-appropriate UI (hide admin features from members)
- Confirm before removing members
- Clear role indicators

**Technical Notes:**
```tsx
// components/team/TeamMembersPage.tsx

const TeamMembersPage = ({ teamId }: { teamId: string }) => {
  const { data: members } = useTeamMembers(teamId);
  const { data: invitations } = useTeamInvitations(teamId);
  const currentUserRole = useCurrentUserRole(teamId);
  
  const canManageMembers = ['owner', 'admin'].includes(currentUserRole);
  
  return (
    <Page>
      <Header>
        <Title>Team Members</Title>
        {canManageMembers && (
          <Button onClick={() => openInviteModal()}>
            Invite Member
          </Button>
        )}
      </Header>
      
      <Section title="Active Members">
        <Table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Role</th>
              <th>Joined</th>
              {canManageMembers && <th>Actions</th>}
            </tr>
          </thead>
          <tbody>
            {members?.map(member => (
              <tr key={member.user_id}>
                <td>
                  <Avatar src={member.avatar} />
                  {member.name}
                </td>
                <td>{member.email}</td>
                <td>
                  {canManageMembers && member.role !== 'owner' ? (
                    <RoleSelect
                      value={member.role}
                      onChange={(role) => updateMemberRole(member.user_id, role)}
                    />
                  ) : (
                    <RoleBadge role={member.role} />
                  )}
                </td>
                <td>{formatDate(member.joined_at)}</td>
                {canManageMembers && (
                  <td>
                    {member.role !== 'owner' && (
                      <IconButton
                        icon="trash"
                        onClick={() => removeMember(member.user_id)}
                      />
                    )}
                  </td>
                )}
              </tr>
            ))}
          </tbody>
        </Table>
      </Section>
      
      {canManageMembers && invitations?.length > 0 && (
        <Section title="Pending Invitations">
          <Table>
            <thead>
              <tr>
                <th>Email</th>
                <th>Role</th>
                <th>Invited By</th>
                <th>Expires</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {invitations.map(inv => (
                <tr key={inv.id}>
                  <td>{inv.email}</td>
                  <td><RoleBadge role={inv.role} /></td>
                  <td>{inv.invited_by_name}</td>
                  <td>{formatDate(inv.expires_at)}</td>
                  <td>
                    <Button size="sm" onClick={() => resendInvitation(inv.id)}>
                      Resend
                    </Button>
                    <IconButton icon="x" onClick={() => cancelInvitation(inv.id)} />
                  </td>
                </tr>
              ))}
            </tbody>
          </Table>
        </Section>
      )}
    </Page>
  );
};
```

---

### TASK-P3-047: Frontend Team Workspace Switcher
**Category:** Teams  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-043  
**Description:**
Update workspace switcher to show personal and team workspaces separately.

**Acceptance Criteria:**
- [ ] Group workspaces: Personal / Team
- [ ] Show team name for team workspaces
- [ ] Visual indicator for current workspace
- [ ] Quick switch between workspaces
- [ ] Show role badge for team workspaces

**Security Considerations:**
- Only show workspaces user has access to
- Clearly distinguish personal from team

**Technical Notes:**
```tsx
// components/workspace/WorkspaceSwitcher.tsx

const WorkspaceSwitcher = () => {
  const { personalWorkspaces, teamWorkspaces } = useWorkspaces();
  const currentWorkspace = useCurrentWorkspace();
  
  return (
    <Dropdown>
      <DropdownTrigger>
        <WorkspaceButton>
          {currentWorkspace.team_id && <Icon name="users" />}
          {currentWorkspace.name}
          <Icon name="chevron-down" />
        </WorkspaceButton>
      </DropdownTrigger>
      
      <DropdownContent>
        <DropdownSection title="Personal Workspaces">
          {personalWorkspaces.map(ws => (
            <DropdownItem
              key={ws.id}
              active={ws.id === currentWorkspace.id}
              onClick={() => switchWorkspace(ws.id)}
            >
              {ws.name}
            </DropdownItem>
          ))}
        </DropdownSection>
        
        {teamWorkspaces.length > 0 && (
          <DropdownSection title="Team Workspaces">
            {teamWorkspaces.map(ws => (
              <DropdownItem
                key={ws.id}
                active={ws.id === currentWorkspace.id}
                onClick={() => switchWorkspace(ws.id)}
              >
                <div>
                  <Icon name="users" />
                  {ws.name}
                  <RoleBadge role={ws.my_role} size="sm" />
                </div>
                <Text size="sm" muted>{ws.team_name}</Text>
              </DropdownItem>
            ))}
          </DropdownSection>
        )}
        
        <DropdownDivider />
        <DropdownItem onClick={() => navigate('/workspaces/new')}>
          <Icon name="plus" />
          Create Workspace
        </DropdownItem>
      </DropdownContent>
    </Dropdown>
  );
};
```

---

### TASK-P3-048: Team Usage Dashboard
**Category:** Teams  
**Type:** Frontend  
**Priority:** P2  
**Estimate:** 5 hours  
**Dependencies:** TASK-P3-044  
**Description:**
Create dashboard showing team usage, activity, and billing.

**Acceptance Criteria:**
- [ ] Member activity overview
- [ ] Usage stats: messages, storage, API calls
- [ ] Billing summary: seats, cost, next invoice
- [ ] Recent activity feed
- [ ] Charts for usage trends

**Security Considerations:**
- Only owners/admins can view full dashboard
- Members see limited stats (their own usage)

**Technical Notes:**
```tsx
// components/team/TeamDashboard.tsx

const TeamDashboard = () => {
  const { data: usage } = useTeamUsage();
  const { data: activity } = useTeamActivity();
  const { data: billing } = useTeamBilling();
  
  return (
    <Dashboard>
      <DashboardHeader>
        <Title>Team Dashboard</Title>
      </DashboardHeader>
      
      <StatsGrid>
        <StatCard
          title="Active Members"
          value={usage.member_count}
          icon="users"
        />
        <StatCard
          title="Messages This Month"
          value={usage.messages_sent}
          trend={usage.message_trend}
          icon="message-circle"
        />
        <StatCard
          title="Storage Used"
          value={formatBytes(usage.storage_used)}
          max={formatBytes(usage.storage_quota)}
          icon="database"
        />
        <StatCard
          title="Monthly Cost"
          value={`₹${billing.total_cost}`}
          subtitle={`${billing.seat_count} seats`}
          icon="credit-card"
        />
      </StatsGrid>
      
      <ChartSection>
        <Chart
          title="Usage Trend"
          data={usage.daily_stats}
          type="line"
        />
      </ChartSection>
      
      <ActivityFeed
        title="Recent Activity"
        activities={activity}
      />
    </Dashboard>
  );
};
```

---

### TASK-P3-049: Ownership Transfer Feature
**Category:** Teams  
**Type:** Backend  
**Priority:** P2  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-042  
**Description:**
Implement ability to transfer team ownership to another member.

**Acceptance Criteria:**
- [ ] `POST /api/teams/:id/transfer-ownership` endpoint
- [ ] Require confirmation from current owner
- [ ] Require acceptance from new owner
- [ ] Update billing subscription to new owner
- [ ] Notification to both parties
- [ ] Audit log entry

**Security Considerations:**
- Only current owner can initiate transfer
- Require explicit confirmation (2-step process)
- New owner must accept within 7 days
- Update Stripe customer immediately

**Technical Notes:**
```python
@router.post("/teams/{team_id}/transfer-ownership")
async def transfer_ownership(
    team_id: UUID,
    data: OwnershipTransferRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    team = db.query(Team).get(team_id)
    
    # Verify current owner
    if team.owner_id != current_user.id:
        raise HTTPException(403, "Only owner can transfer ownership")
    
    # Verify new owner is a member
    new_member = db.query(TeamMember).filter(
        TeamMember.team_id == team_id,
        TeamMember.user_id == data.new_owner_id
    ).first()
    
    if not new_member:
        raise HTTPException(400, "New owner must be a team member")
    
    # Create transfer request
    transfer = OwnershipTransferRequest(
        team_id=team_id,
        from_user_id=current_user.id,
        to_user_id=data.new_owner_id,
        expires_at=datetime.utcnow() + timedelta(days=7)
    )
    db.add(transfer)
    db.commit()
    
    # Send notification to new owner
    send_notification(
        data.new_owner_id,
        f"{current_user.name} wants to transfer team ownership to you"
    )
    
    return transfer

@router.post("/teams/transfer-requests/{request_id}/accept")
async def accept_ownership_transfer(
    request_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    request = db.query(OwnershipTransferRequest).get(request_id)
    
    if request.to_user_id != current_user.id:
        raise HTTPException(403, "Not authorized")
    
    if datetime.utcnow() > request.expires_at:
        raise HTTPException(400, "Transfer request expired")
    
    # Transfer ownership
    team = db.query(Team).get(request.team_id)
    old_owner_id = team.owner_id
    team.owner_id = current_user.id
    
    # Update roles
    db.query(TeamMember).filter(
        TeamMember.team_id == team.id,
        TeamMember.user_id == old_owner_id
    ).update({"role": TeamRole.ADMIN})
    
    db.query(TeamMember).filter(
        TeamMember.team_id == team.id,
        TeamMember.user_id == current_user.id
    ).update({"role": TeamRole.OWNER})
    
    # Update Stripe subscription
    transfer_stripe_subscription(old_owner_id, current_user.id)
    
    db.commit()
    
    log_team_activity(team.id, current_user.id, "ownership_transferred")
    
    return {"success": True}
```

---

### TASK-P3-050: Team Settings Page
**Category:** Teams  
**Type:** Frontend  
**Priority:** P2  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-046  
**Description:**
Create team settings page for owners/admins.

**Acceptance Criteria:**
- [ ] General settings: team name, description
- [ ] Billing settings (owner only)
- [ ] Member permissions configuration
- [ ] Danger zone: transfer ownership, delete team
- [ ] Activity log viewer

**Security Considerations:**
- Role-based UI (hide owner-only sections from admins)
- Confirm destructive actions

**Technical Notes:**
```tsx
// pages/TeamSettingsPage.tsx

const TeamSettingsPage = () => {
  const { teamId } = useParams();
  const role = useCurrentUserRole(teamId);
  const isOwner = role === 'owner';
  
  return (
    <SettingsPage>
      <SettingsSection title="General">
        <FormField label="Team Name">
          <Input name="name" />
        </FormField>
        <FormField label="Description">
          <Textarea name="description" />
        </FormField>
        <Button>Save Changes</Button>
      </SettingsSection>
      
      {isOwner && (
        <SettingsSection title="Billing">
          <BillingCard />
          <Button onClick={() => navigate('/billing')}>
            Manage Subscription
          </Button>
        </SettingsSection>
      )}
      
      <SettingsSection title="Activity Log">
        <ActivityLogTable teamId={teamId} />
      </SettingsSection>
      
      {isOwner && (
        <SettingsSection title="Danger Zone" variant="danger">
          <DangerAction
            title="Transfer Ownership"
            description="Transfer team ownership to another member"
            action={<Button variant="danger-outline">Transfer</Button>}
          />
          <DangerAction
            title="Delete Team"
            description="Permanently delete this team and all data"
            action={<Button variant="danger">Delete Team</Button>}
          />
        </SettingsSection>
      )}
    </SettingsPage>
  );
};
```

---

### TASK-P3-051: Team Invitation Email Template
**Category:** Teams  
**Type:** Backend  
**Priority:** P2  
**Estimate:** 3 hours  
**Dependencies:** TASK-P3-040  
**Description:**
Create professional email template for team invitations.

**Acceptance Criteria:**
- [ ] HTML email template
- [ ] Include: team name, inviter name, role
- [ ] Accept/Decline buttons
- [ ] Expiration date
- [ ] Branding (AgentForge logo)
- [ ] Mobile-responsive

**Security Considerations:**
- Use unique token in links
- Expire links after 7 days
- Don't include sensitive information

**Technical Notes:**
```html
<!-- templates/email/team_invitation.html -->

<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Team Invitation - AgentForge</title>
</head>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
  <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
    <img src="https://agentforge.com/logo.png" alt="AgentForge" style="width: 150px;">
    
    <h1>You've been invited to join a team!</h1>
    
    <p>Hi there,</p>
    
    <p>
      <strong>{{ inviter_name }}</strong> has invited you to join the 
      <strong>{{ team_name }}</strong> team on AgentForge as a 
      <strong>{{ role }}</strong>.
    </p>
    
    <div style="background: #f4f4f4; padding: 20px; border-radius: 8px; margin: 20px 0;">
      <h3 style="margin-top: 0;">What this means:</h3>
      <ul>
        <li>You'll have {{ role_description }} access to team workspaces</li>
        <li>Collaborate with team members on shared agents and files</li>
        <li>Access team integrations and resources</li>
      </ul>
    </div>
    
    <div style="text-align: center; margin: 30px 0;">
      <a href="{{ accept_url }}" style="background: #4F46E5; color: white; padding: 12px 30px; text-decoration: none; border-radius: 6px; display: inline-block; margin: 10px;">
        Accept Invitation
      </a>
      <a href="{{ decline_url }}" style="color: #666; padding: 12px 30px; text-decoration: none; display: inline-block; margin: 10px;">
        Decline
      </a>
    </div>
    
    <p style="color: #666; font-size: 14px;">
      This invitation expires on <strong>{{ expires_at }}</strong>.
      If you don't accept by then, you'll need to request a new invitation.
    </p>
    
    <hr style="border: none; border-top: 1px solid #ddd; margin: 30px 0;">
    
    <p style="color: #999; font-size: 12px;">
      If you weren't expecting this invitation, you can safely ignore this email.
    </p>
  </div>
</body>
</html>
```

---

### TASK-P3-052: Multi-workspace Support for Agents
**Category:** Teams  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-043  
**Description:**
Allow agents to access files across multiple team workspaces.

**Acceptance Criteria:**
- [ ] Agent can be assigned to multiple workspaces
- [ ] RAG search across all assigned workspaces
- [ ] Filter search results by workspace
- [ ] UI to select workspaces for agent
- [ ] Respect RBAC when searching

**Security Considerations:**
- Agent can only search workspaces user has access to
- Apply role-based filtering to search results
- Don't leak content from unauthorized workspaces

**Technical Notes:**
```python
# Extend AgentWorkspace association table

class AgentWorkspace(Base):
    __tablename__ = "agent_workspaces"
    
    agent_id = Column(UUID, ForeignKey("agents.id"), primary_key=True)
    workspace_id = Column(UUID, ForeignKey("workspaces.id"), primary_key=True)
    
    agent = relationship("Agent")
    workspace = relationship("Workspace")

# Update RAG search to include multiple workspaces

async def search_agent_documents(
    agent_id: UUID,
    query: str,
    user_id: UUID
) -> List[Dict]:
    # Get workspaces agent has access to
    agent_workspaces = db.query(AgentWorkspace).filter(
        AgentWorkspace.agent_id == agent_id
    ).all()
    
    # Verify user has access to each workspace
    accessible_workspace_ids = []
    for aw in agent_workspaces:
        if has_team_permission(aw.workspace_id, user_id, Permission.VIEW_WORKSPACE):
            accessible_workspace_ids.append(aw.workspace_id)
    
    # Get folder IDs from accessible workspaces
    folder_ids = db.query(Folder.id).filter(
        Folder.workspace_id.in_(accessible_workspace_ids)
    ).all()
    
    # Search across all folders
    results = await rag_service.search(
        user_id=user_id,
        query=query,
        folder_ids=[f.id for f in folder_ids],
        top_k=10
    )
    
    return results
```

---

## 4. Agent Marketplace (14 tasks)

### TASK-P3-053: Marketplace Data Model
**Category:** Marketplace  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** None  
**Description:**
Create data model for agent marketplace with categories, ratings, and analytics.

**Acceptance Criteria:**
- [ ] Create `marketplace_listings` table
- [ ] Create `marketplace_categories` table
- [ ] Create `marketplace_reviews` table
- [ ] Create `marketplace_installs` table for tracking
- [ ] Support tags/keywords
- [ ] Featured listings flag

**Security Considerations:**
- Approve listings before publishing (optional)
- Moderate reviews for spam/abuse
- Prevent fake install count inflation
- Rate limiting on reviews

**Technical Notes:**
```python
# app/models/marketplace.py

class MarketplaceCategory(Base):
    __tablename__ = "marketplace_categories"
    
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    name = Column(String, unique=True, nullable=False)
    slug = Column(String, unique=True, nullable=False)
    description = Column(Text)
    icon = Column(String)
    display_order = Column(Integer, default=0)

class MarketplaceListing(Base):
    __tablename__ = "marketplace_listings"
    
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    agent_id = Column(UUID, ForeignKey("agents.id"), unique=True)
    publisher_id = Column(UUID, ForeignKey("users.id"))
    
    # Listing details
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    short_description = Column(String(200))
    category_id = Column(UUID, ForeignKey("marketplace_categories.id"))
    tags = Column(ARRAY(String))
    
    # Media
    icon = Column(String)
    screenshots = Column(ARRAY(String))
    demo_video_url = Column(String)
    
    # Status
    status = Column(String, default="pending")  # pending, approved, rejected
    featured = Column(Boolean, default=False)
    is_public = Column(Boolean, default=True)
    
    # Analytics
    install_count = Column(Integer, default=0)
    view_count = Column(Integer, default=0)
    average_rating = Column(Float, default=0.0)
    review_count = Column(Integer, default=0)
    
    # Timestamps
    published_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    agent = relationship("Agent")
    publisher = relationship("User")
    category = relationship("MarketplaceCategory")
    reviews = relationship("MarketplaceReview", back_populates="listing")

class MarketplaceReview(Base):
    __tablename__ = "marketplace_reviews"
    
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    listing_id = Column(UUID, ForeignKey("marketplace_listings.id"))
    user_id = Column(UUID, ForeignKey("users.id"))
    
    rating = Column(Integer, nullable=False)  # 1-5 stars
    review_text = Column(Text)
    helpful_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    listing = relationship("MarketplaceListing", back_populates="reviews")
    user = relationship("User")
    
    __table_args__ = (
        UniqueConstraint('listing_id', 'user_id', name='one_review_per_user'),
    )

class MarketplaceInstall(Base):
    __tablename__ = "marketplace_installs"
    
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    listing_id = Column(UUID, ForeignKey("marketplace_listings.id"))
    user_id = Column(UUID, ForeignKey("users.id"))
    installed_agent_id = Column(UUID, ForeignKey("agents.id"))  # Cloned agent
    
    installed_at = Column(DateTime, default=datetime.utcnow)
    
    listing = relationship("MarketplaceListing")
    user = relationship("User")
```

---

### TASK-P3-054: Agent Publishing API
**Category:** Marketplace  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 5 hours  
**Dependencies:** TASK-P3-053  
**Description:**
Create API endpoints to publish agents to marketplace.

**Acceptance Criteria:**
- [ ] `POST /api/marketplace/publish` - Submit agent for listing
- [ ] Validate agent configuration
- [ ] Require: title, description, category, icon
- [ ] Support screenshots upload
- [ ] Set status to "pending" (auto-approve for now)
- [ ] Only paid users can publish

**Security Considerations:**
- Verify user owns the agent
- Sanitize description (XSS prevention)
- Limit: 10 published agents per user
- Moderate listings for abuse

**Technical Notes:**
```python
# app/api/v1/marketplace.py

@router.post("/marketplace/publish")
async def publish_agent(
    data: MarketplacePublishRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check permission (Pro plan)
    if user.plan not in [UserPlan.PRO, UserPlan.TEAM]:
        raise HTTPException(403, "Publishing requires Pro or Team plan")
    
    # Verify agent ownership
    agent = verify_agent_ownership(data.agent_id, user.id, db)
    
    # Check limit
    existing_listings = db.query(MarketplaceListing).filter(
        MarketplaceListing.publisher_id == user.id
    ).count()
    
    if existing_listings >= 10:
        raise HTTPException(400, "Maximum 10 published agents reached")
    
    # Check if already listed
    existing = db.query(MarketplaceListing).filter(
        MarketplaceListing.agent_id == data.agent_id
    ).first()
    
    if existing:
        raise HTTPException(400, "Agent already published")
    
    # Validate category
    category = db.query(MarketplaceCategory).get(data.category_id)
    if not category:
        raise HTTPException(400, "Invalid category")
    
    # Create listing
    listing = MarketplaceListing(
        agent_id=data.agent_id,
        publisher_id=user.id,
        title=sanitize_html(data.title),
        description=sanitize_html(data.description),
        short_description=sanitize_html(data.short_description),
        category_id=data.category_id,
        tags=data.tags,
        icon=data.icon,
        screenshots=data.screenshots,
        status="approved",  # Auto-approve for now
        published_at=datetime.utcnow()
    )
    db.add(listing)
    db.commit()
    
    return listing
```

---

### TASK-P3-055: Marketplace Browse API
**Category:** Marketplace  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 5 hours  
**Dependencies:** TASK-P3-054  
**Description:**
Create API to browse, search, and filter marketplace listings.

**Acceptance Criteria:**
- [ ] `GET /api/marketplace/listings` - Browse with pagination
- [ ] Filter by category, tags
- [ ] Sort by: popular, recent, rating, trending
- [ ] Search by title/description (full-text search)
- [ ] Return: listing details, publisher info, stats
- [ ] Cache popular listings

**Security Considerations:**
- Only return approved listings
- Rate limit search queries
- Cache heavily to reduce DB load

**Technical Notes:**
```python
# app/api/v1/marketplace.py

@router.get("/marketplace/listings")
async def browse_marketplace(
    category: Optional[str] = None,
    tags: Optional[List[str]] = Query(None),
    search: Optional[str] = None,
    sort: str = "popular",
    page: int = 1,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    query = db.query(MarketplaceListing).filter(
        MarketplaceListing.status == "approved",
        MarketplaceListing.is_public == True
    )
    
    # Filter by category
    if category:
        cat = db.query(MarketplaceCategory).filter(
            MarketplaceCategory.slug == category
        ).first()
        if cat:
            query = query.filter(MarketplaceListing.category_id == cat.id)
    
    # Filter by tags
    if tags:
        query = query.filter(MarketplaceListing.tags.overlap(tags))
    
    # Search
    if search:
        search_vector = func.to_tsvector('english', MarketplaceListing.title + ' ' + MarketplaceListing.description)
        search_query = func.to_tsquery('english', search)
        query = query.filter(search_vector.op('@@')(search_query))
    
    # Sort
    if sort == "popular":
        query = query.order_by(MarketplaceListing.install_count.desc())
    elif sort == "recent":
        query = query.order_by(MarketplaceListing.published_at.desc())
    elif sort == "rating":
        query = query.order_by(MarketplaceListing.average_rating.desc())
    elif sort == "trending":
        # Calculate trending score (installs in last 7 days)
        query = query.order_by(MarketplaceListing.install_count.desc())  # Simplified
    
    # Paginate
    offset = (page - 1) * limit
    total = query.count()
    listings = query.offset(offset).limit(limit).all()
    
    return {
        "listings": [format_listing(l) for l in listings],
        "total": total,
        "page": page,
        "pages": (total + limit - 1) // limit
    }

def format_listing(listing: MarketplaceListing) -> Dict:
    return {
        "id": listing.id,
        "title": listing.title,
        "description": listing.short_description or listing.description[:200],
        "icon": listing.icon,
        "category": listing.category.name,
        "publisher": {
            "id": listing.publisher_id,
            "name": listing.publisher.name
        },
        "stats": {
            "installs": listing.install_count,
            "rating": listing.average_rating,
            "reviews": listing.review_count
        },
        "tags": listing.tags,
        "published_at": listing.published_at
    }
```

---

### TASK-P3-056: Agent Installation/Clone API
**Category:** Marketplace  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-055  
**Description:**
Implement agent installation from marketplace (clone to user's workspace).

**Acceptance Criteria:**
- [ ] `POST /api/marketplace/listings/:id/install` endpoint
- [ ] Clone agent configuration to user's workspace
- [ ] Don't copy files or integrations (security)
- [ ] Increment install count
- [ ] Track installation for analytics
- [ ] Return cloned agent ID

**Security Considerations:**
- Don't share private data (files, API keys)
- Clone only agent configuration (system prompt, tools)
- Verify user has appropriate plan for agent features
- Rate limit: 10 installs per hour per user

**Technical Notes:**
```python
@router.post("/marketplace/listings/{listing_id}/install")
async def install_agent(
    listing_id: UUID,
    target_workspace_id: UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get listing
    listing = db.query(MarketplaceListing).get(listing_id)
    if not listing or listing.status != "approved":
        raise HTTPException(404, "Listing not found")
    
    # Verify workspace ownership
    workspace = verify_workspace_ownership(target_workspace_id, user.id, db)
    
    # Get source agent
    source_agent = db.query(Agent).get(listing.agent_id)
    
    # Clone agent (configuration only)
    cloned_agent = Agent(
        workspace_id=target_workspace_id,
        name=f"{source_agent.name} (from Marketplace)",
        avatar=source_agent.avatar,
        system_prompt=source_agent.system_prompt,
        language=source_agent.language,
        template_id=str(listing.id)  # Track source listing
    )
    db.add(cloned_agent)
    
    # Clone tools (but not integrations)
    for tool in source_agent.tools:
        if tool.enabled:
            agent_tool = AgentTool(
                agent_id=cloned_agent.id,
                tool_name=tool.tool_name,
                enabled=True
            )
            db.add(agent_tool)
    
    # Update install count
    listing.install_count += 1
    
    # Track installation
    install = MarketplaceInstall(
        listing_id=listing.id,
        user_id=user.id,
        installed_agent_id=cloned_agent.id
    )
    db.add(install)
    
    db.commit()
    
    return {
        "success": True,
        "agent_id": cloned_agent.id,
        "message": f"Agent installed successfully"
    }
```

---

### TASK-P3-057: Rating & Review System
**Category:** Marketplace  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-056  
**Description:**
Implement rating and review system for marketplace agents.

**Acceptance Criteria:**
- [ ] `POST /api/marketplace/listings/:id/reviews` - Submit review
- [ ] Rating: 1-5 stars (required)
- [ ] Review text: optional, max 1000 characters
- [ ] One review per user per listing
- [ ] Update listing average rating
- [ ] `GET /api/marketplace/listings/:id/reviews` - List reviews

**Security Considerations:**
- User must have installed agent to review
- Moderate reviews for spam/abuse
- Rate limit: 10 reviews per day per user
- Sanitize review text (XSS)

**Technical Notes:**
```python
@router.post("/marketplace/listings/{listing_id}/reviews")
async def submit_review(
    listing_id: UUID,
    data: ReviewCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify user installed the agent
    install = db.query(MarketplaceInstall).filter(
        MarketplaceInstall.listing_id == listing_id,
        MarketplaceInstall.user_id == user.id
    ).first()
    
    if not install:
        raise HTTPException(400, "You must install this agent before reviewing")
    
    # Check existing review
    existing = db.query(MarketplaceReview).filter(
        MarketplaceReview.listing_id == listing_id,
        MarketplaceReview.user_id == user.id
    ).first()
    
    if existing:
        raise HTTPException(400, "You already reviewed this agent")
    
    # Create review
    review = MarketplaceReview(
        listing_id=listing_id,
        user_id=user.id,
        rating=data.rating,
        review_text=sanitize_html(data.review_text) if data.review_text else None
    )
    db.add(review)
    
    # Update listing stats
    listing = db.query(MarketplaceListing).get(listing_id)
    listing.review_count += 1
    
    # Recalculate average rating
    avg = db.query(func.avg(MarketplaceReview.rating)).filter(
        MarketplaceReview.listing_id == listing_id
    ).scalar()
    listing.average_rating = round(avg, 2)
    
    db.commit()
    
    return review
```

---

### TASK-P3-058: Marketplace Categories & Tags
**Category:** Marketplace  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P3-053  
**Description:**
Create and seed marketplace categories and implement tag system.

**Acceptance Criteria:**
- [ ] `GET /api/marketplace/categories` - List all categories
- [ ] Seed default categories: Productivity, Data Analytics, DevOps, Finance, etc.
- [ ] Tag autocomplete endpoint
- [ ] Popular tags endpoint
- [ ] Category icons and descriptions

**Security Considerations:**
- Only admins can create/modify categories
- Validate tags against allowlist or sanitize

**Technical Notes:**
```python
# Default categories to seed
DEFAULT_CATEGORIES = [
    {"name": "Productivity", "slug": "productivity", "icon": "⚡", "description": "Boost your productivity"},
    {"name": "Data Analytics", "slug": "data-analytics", "icon": "📊", "description": "Analyze and visualize data"},
    {"name": "DevOps", "slug": "devops", "icon": "🖥️", "description": "Server management and automation"},
    {"name": "Finance", "slug": "finance", "icon": "💰", "description": "Financial analysis and tracking"},
    {"name": "Writing", "slug": "writing", "icon": "✍️", "description": "Content creation and editing"},
    {"name": "Research", "slug": "research", "icon": "🔍", "description": "Web research and summarization"},
    {"name": "Customer Support", "slug": "customer-support", "icon": "💬", "description": "Help desk and support"},
    {"name": "Marketing", "slug": "marketing", "icon": "📢", "description": "Marketing and social media"},
    {"name": "Education", "slug": "education", "icon": "📚", "description": "Learning and tutoring"},
    {"name": "Other", "slug": "other", "icon": "🔧", "description": "Miscellaneous agents"}
]

@router.get("/marketplace/categories")
async def list_categories(db: Session = Depends(get_db)):
    categories = db.query(MarketplaceCategory).order_by(
        MarketplaceCategory.display_order
    ).all()
    
    return [
        {
            "id": cat.id,
            "name": cat.name,
            "slug": cat.slug,
            "icon": cat.icon,
            "description": cat.description,
            "agent_count": db.query(MarketplaceListing).filter(
                MarketplaceListing.category_id == cat.id,
                MarketplaceListing.status == "approved"
            ).count()
        }
        for cat in categories
    ]
```

---

### TASK-P3-059: Frontend Marketplace Browse Page
**Category:** Marketplace  
**Type:** Frontend  
**Priority:** P0  
**Estimate:** 6 hours  
**Dependencies:** TASK-P3-055  
**Description:**
Create marketplace browse page with categories, search, and filtering.

**Acceptance Criteria:**
- [ ] Category sidebar/tabs
- [ ] Search bar with autocomplete
- [ ] Sort dropdown: Popular, Recent, Top Rated
- [ ] Agent cards grid
- [ ] Pagination or infinite scroll
- [ ] Filter by tags
- [ ] Featured agents section

**Security Considerations:**
- Sanitize search input
- No sensitive data in listings

**Technical Notes:**
```tsx
// pages/MarketplacePage.tsx

const MarketplacePage = () => {
  const [category, setCategory] = useState<string | null>(null);
  const [search, setSearch] = useState('');
  const [sort, setSort] = useState('popular');
  const [page, setPage] = useState(1);
  
  const { data: categories } = useMarketplaceCategories();
  const { data: listings, isLoading } = useMarketplaceListings({
    category, search, sort, page
  });
  
  return (
    <Page>
      <Header>
        <Title>Agent Marketplace</Title>
        <SearchBar
          value={search}
          onChange={setSearch}
          placeholder="Search agents..."
        />
      </Header>
      
      <Layout>
        <Sidebar>
          <CategoryList
            categories={categories}
            selected={category}
            onSelect={setCategory}
          />
        </Sidebar>
        
        <Main>
          <Toolbar>
            <SortSelect value={sort} onChange={setSort}>
              <option value="popular">Most Popular</option>
              <option value="recent">Recently Added</option>
              <option value="rating">Top Rated</option>
            </SortSelect>
          </Toolbar>
          
          {isLoading ? (
            <LoadingGrid />
          ) : (
            <>
              <AgentGrid>
                {listings?.listings.map(listing => (
                  <AgentCard key={listing.id} listing={listing} />
                ))}
              </AgentGrid>
              
              <Pagination
                current={page}
                total={listings?.pages || 1}
                onChange={setPage}
              />
            </>
          )}
        </Main>
      </Layout>
    </Page>
  );
};

const AgentCard = ({ listing }) => (
  <Card onClick={() => navigate(`/marketplace/${listing.id}`)}>
    <CardIcon>{listing.icon}</CardIcon>
    <CardTitle>{listing.title}</CardTitle>
    <CardDescription>{listing.description}</CardDescription>
    <CardFooter>
      <Rating value={listing.stats.rating} />
      <InstallCount>{listing.stats.installs} installs</InstallCount>
    </CardFooter>
    <PublisherInfo>by {listing.publisher.name}</PublisherInfo>
  </Card>
);
```

---

### TASK-P3-060: Frontend Agent Detail Page
**Category:** Marketplace  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 5 hours  
**Dependencies:** TASK-P3-059  
**Description:**
Create detailed agent page with description, screenshots, reviews, and install button.

**Acceptance Criteria:**
- [ ] Full description with markdown rendering
- [ ] Screenshot gallery
- [ ] Install button (select workspace)
- [ ] Reviews section with pagination
- [ ] Publisher profile link
- [ ] Similar agents section
- [ ] Share button

**Security Considerations:**
- Sanitize markdown content
- Validate screenshot URLs

**Technical Notes:**
```tsx
// pages/MarketplaceDetailPage.tsx

const MarketplaceDetailPage = () => {
  const { listingId } = useParams();
  const { data: listing } = useMarketplaceListing(listingId);
  const { data: reviews } = useListingReviews(listingId);
  const [showInstallModal, setShowInstallModal] = useState(false);
  
  if (!listing) return <Loading />;
  
  return (
    <Page>
      <Header>
        <BackButton to="/marketplace" />
        <AgentIcon size="lg">{listing.icon}</AgentIcon>
        <div>
          <Title>{listing.title}</Title>
          <Subtitle>by {listing.publisher.name}</Subtitle>
          <CategoryBadge>{listing.category.name}</CategoryBadge>
        </div>
        <Actions>
          <Button variant="primary" onClick={() => setShowInstallModal(true)}>
            Install Agent
          </Button>
          <ShareButton listing={listing} />
        </Actions>
      </Header>
      
      <Stats>
        <Stat icon="download" label="Installs" value={listing.install_count} />
        <Stat icon="star" label="Rating" value={listing.average_rating} />
        <Stat icon="message" label="Reviews" value={listing.review_count} />
      </Stats>
      
      {listing.screenshots?.length > 0 && (
        <ScreenshotGallery images={listing.screenshots} />
      )}
      
      <Section title="Description">
        <Markdown>{listing.description}</Markdown>
      </Section>
      
      <Section title="Capabilities">
        <ToolList tools={listing.agent.tools} />
      </Section>
      
      <Section title="Reviews">
        <ReviewList reviews={reviews} />
        <WriteReviewButton listingId={listingId} />
      </Section>
      
      <InstallModal
        open={showInstallModal}
        onClose={() => setShowInstallModal(false)}
        listing={listing}
      />
    </Page>
  );
};
```

---

### TASK-P3-061: Agent Publishing UI
**Category:** Marketplace  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 5 hours  
**Dependencies:** TASK-P3-054  
**Description:**
Create UI for users to publish their agents to marketplace.

**Acceptance Criteria:**
- [ ] Select agent from user's agents
- [ ] Add marketplace-specific info (title, description, screenshots)
- [ ] Category and tag selection
- [ ] Preview before publishing
- [ ] Edit/unpublish existing listings
- [ ] View listing stats

**Security Considerations:**
- Only show user's own agents
- Validate all inputs

**Technical Notes:**
```tsx
// pages/PublishAgentPage.tsx

const PublishAgentPage = () => {
  const { agentId } = useParams();
  const { data: agent } = useAgent(agentId);
  const { data: categories } = useMarketplaceCategories();
  const [step, setStep] = useState(1);
  
  const form = useForm({
    defaultValues: {
      title: agent?.name || '',
      description: '',
      short_description: '',
      category_id: '',
      tags: [],
      icon: agent?.avatar || '🤖',
      screenshots: []
    }
  });
  
  return (
    <Page>
      <Header>
        <Title>Publish to Marketplace</Title>
      </Header>
      
      <Stepper current={step}>
        <Step title="Basic Info" />
        <Step title="Details" />
        <Step title="Media" />
        <Step title="Preview" />
      </Stepper>
      
      <Form {...form}>
        {step === 1 && (
          <BasicInfoStep>
            <FormField name="title" label="Agent Title">
              <Input maxLength={100} required />
            </FormField>
            <FormField name="short_description" label="Short Description">
              <Input maxLength={200} required />
              <FieldHint>Shown in listing cards</FieldHint>
            </FormField>
            <FormField name="category_id" label="Category">
              <CategorySelect categories={categories} required />
            </FormField>
          </BasicInfoStep>
        )}
        
        {step === 2 && (
          <DetailsStep>
            <FormField name="description" label="Full Description">
              <MarkdownEditor maxLength={5000} />
              <FieldHint>Supports Markdown formatting</FieldHint>
            </FormField>
            <FormField name="tags" label="Tags">
              <TagInput max={10} />
            </FormField>
          </DetailsStep>
        )}
        
        {step === 3 && (
          <MediaStep>
            <FormField name="icon" label="Icon">
              <EmojiPicker />
            </FormField>
            <FormField name="screenshots" label="Screenshots">
              <ImageUpload max={5} />
              <FieldHint>Show how your agent works</FieldHint>
            </FormField>
          </MediaStep>
        )}
        
        {step === 4 && (
          <PreviewStep>
            <AgentCard listing={form.getValues()} />
            <Alert>
              Once published, your agent will be available to all AgentForge users.
            </Alert>
          </PreviewStep>
        )}
        
        <FormActions>
          {step > 1 && (
            <Button variant="outline" onClick={() => setStep(s => s - 1)}>
              Back
            </Button>
          )}
          {step < 4 ? (
            <Button onClick={() => setStep(s => s + 1)}>Continue</Button>
          ) : (
            <Button variant="primary" onClick={form.handleSubmit(onPublish)}>
              Publish Agent
            </Button>
          )}
        </FormActions>
      </Form>
    </Page>
  );
};
```

---

### TASK-P3-062: Featured Agents System
**Category:** Marketplace  
**Type:** Backend  
**Priority:** P2  
**Estimate:** 3 hours  
**Dependencies:** TASK-P3-055  
**Description:**
Implement featured agents selection and display.

**Acceptance Criteria:**
- [ ] Admin can mark agents as featured
- [ ] Featured agents appear first in marketplace
- [ ] Special "Featured" badge
- [ ] Rotation/scheduling (future)
- [ ] `GET /api/marketplace/featured` endpoint

**Security Considerations:**
- Only admins can feature agents
- Log featuring decisions

**Technical Notes:**
```python
@router.get("/marketplace/featured")
async def get_featured_agents(
    limit: int = 6,
    db: Session = Depends(get_db)
):
    featured = db.query(MarketplaceListing).filter(
        MarketplaceListing.status == "approved",
        MarketplaceListing.featured == True
    ).order_by(
        MarketplaceListing.install_count.desc()
    ).limit(limit).all()
    
    return [format_listing(l) for l in featured]

# Admin endpoint
@router.patch("/admin/marketplace/listings/{listing_id}/feature")
async def toggle_featured(
    listing_id: UUID,
    featured: bool,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    listing = db.query(MarketplaceListing).get(listing_id)
    if not listing:
        raise HTTPException(404, "Listing not found")
    
    listing.featured = featured
    db.commit()
    
    log_admin_action(admin.id, "feature_listing", listing_id, {"featured": featured})
    
    return listing
```

---

### TASK-P3-063: Creator Profile Page
**Category:** Marketplace  
**Type:** Frontend  
**Priority:** P2  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-059  
**Description:**
Create public profile page for agent creators.

**Acceptance Criteria:**
- [ ] Display creator name, avatar, bio
- [ ] List all published agents
- [ ] Total installs and reviews
- [ ] Join date
- [ ] Contact/follow button (future)

**Security Considerations:**
- Only show public information
- Don't expose email or private data

**Technical Notes:**
```tsx
// pages/CreatorProfilePage.tsx

const CreatorProfilePage = () => {
  const { userId } = useParams();
  const { data: profile } = useCreatorProfile(userId);
  const { data: listings } = useCreatorListings(userId);
  
  return (
    <Page>
      <ProfileHeader>
        <Avatar src={profile?.avatar} size="xl" />
        <div>
          <Name>{profile?.name}</Name>
          <Bio>{profile?.bio || 'Agent creator on AgentForge'}</Bio>
          <JoinDate>Member since {formatDate(profile?.created_at)}</JoinDate>
        </div>
      </ProfileHeader>
      
      <Stats>
        <Stat label="Agents Published" value={profile?.listing_count} />
        <Stat label="Total Installs" value={profile?.total_installs} />
        <Stat label="Average Rating" value={profile?.average_rating} />
      </Stats>
      
      <Section title="Published Agents">
        <AgentGrid>
          {listings?.map(listing => (
            <AgentCard key={listing.id} listing={listing} />
          ))}
        </AgentGrid>
      </Section>
    </Page>
  );
};
```

---

### TASK-P3-064: Marketplace Analytics for Publishers
**Category:** Marketplace  
**Type:** Backend  
**Priority:** P2  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-056  
**Description:**
Implement analytics dashboard for agent publishers.

**Acceptance Criteria:**
- [ ] Track: views, installs, reviews per listing
- [ ] Daily/weekly/monthly stats
- [ ] Geographic distribution (future)
- [ ] API endpoint for publisher stats
- [ ] Conversion rate (views to installs)

**Security Considerations:**
- Only show stats for user's own listings
- Aggregate data to prevent fingerprinting

**Technical Notes:**
```python
@router.get("/marketplace/my-listings/stats")
async def get_publisher_stats(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    listings = db.query(MarketplaceListing).filter(
        MarketplaceListing.publisher_id == user.id
    ).all()
    
    stats = {
        "total_listings": len(listings),
        "total_installs": sum(l.install_count for l in listings),
        "total_views": sum(l.view_count for l in listings),
        "average_rating": sum(l.average_rating for l in listings) / len(listings) if listings else 0,
        "listings": [
            {
                "id": l.id,
                "title": l.title,
                "installs": l.install_count,
                "views": l.view_count,
                "rating": l.average_rating,
                "reviews": l.review_count,
                "conversion_rate": round(l.install_count / l.view_count * 100, 2) if l.view_count > 0 else 0
            }
            for l in listings
        ]
    }
    
    return stats
```

---

### TASK-P3-065: Listing Moderation System
**Category:** Marketplace  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-054  
**Description:**
Implement basic moderation for marketplace listings.

**Acceptance Criteria:**
- [ ] Admin review queue for new listings
- [ ] Approve/reject with reason
- [ ] Report listing feature
- [ ] Auto-flag suspicious content
- [ ] Email notifications to publishers

**Security Considerations:**
- Admin-only access to moderation queue
- Log all moderation actions
- Allow publishers to appeal

**Technical Notes:**
```python
# Moderation endpoints

@router.get("/admin/marketplace/moderation-queue")
async def get_moderation_queue(
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    pending = db.query(MarketplaceListing).filter(
        MarketplaceListing.status == "pending"
    ).order_by(MarketplaceListing.created_at).all()
    
    return pending

@router.post("/admin/marketplace/listings/{listing_id}/moderate")
async def moderate_listing(
    listing_id: UUID,
    action: ModerationAction,  # approve, reject
    reason: Optional[str] = None,
    admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    listing = db.query(MarketplaceListing).get(listing_id)
    
    if action == ModerationAction.APPROVE:
        listing.status = "approved"
        listing.published_at = datetime.utcnow()
        # Notify publisher
        send_email(listing.publisher.email, "agent_approved", {"title": listing.title})
    
    elif action == ModerationAction.REJECT:
        listing.status = "rejected"
        # Notify publisher with reason
        send_email(listing.publisher.email, "agent_rejected", {
            "title": listing.title,
            "reason": reason
        })
    
    log_moderation_action(admin.id, listing_id, action, reason)
    db.commit()
    
    return listing

@router.post("/marketplace/listings/{listing_id}/report")
async def report_listing(
    listing_id: UUID,
    reason: str,
    details: Optional[str] = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    report = ListingReport(
        listing_id=listing_id,
        reporter_id=user.id,
        reason=reason,
        details=details
    )
    db.add(report)
    db.commit()
    
    # Notify admins if threshold reached
    report_count = db.query(ListingReport).filter(
        ListingReport.listing_id == listing_id,
        ListingReport.status == "pending"
    ).count()
    
    if report_count >= 3:
        send_admin_notification("Listing flagged for review", listing_id)
    
    return {"success": True}
```

---

### TASK-P3-066: Similar Agents Recommendations
**Category:** Marketplace  
**Type:** Backend  
**Priority:** P2  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-055  
**Description:**
Implement recommendation system for similar agents.

**Acceptance Criteria:**
- [ ] `GET /api/marketplace/listings/:id/similar` endpoint
- [ ] Find similar agents by: category, tags, tools
- [ ] Exclude already installed agents
- [ ] Return 4-6 recommendations
- [ ] Cache recommendations

**Security Considerations:**
- Only recommend approved listings
- Don't expose recommendation algorithm details

**Technical Notes:**
```python
@router.get("/marketplace/listings/{listing_id}/similar")
async def get_similar_agents(
    listing_id: UUID,
    limit: int = 6,
    user: User = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    listing = db.query(MarketplaceListing).get(listing_id)
    if not listing:
        raise HTTPException(404, "Listing not found")
    
    # Get user's installed agents to exclude
    installed_ids = []
    if user:
        installed = db.query(MarketplaceInstall.listing_id).filter(
            MarketplaceInstall.user_id == user.id
        ).all()
        installed_ids = [i.listing_id for i in installed]
    
    # Find similar by category and tags
    similar = db.query(MarketplaceListing).filter(
        MarketplaceListing.id != listing_id,
        MarketplaceListing.id.notin_(installed_ids),
        MarketplaceListing.status == "approved",
        or_(
            MarketplaceListing.category_id == listing.category_id,
            MarketplaceListing.tags.overlap(listing.tags)
        )
    ).order_by(
        # Prioritize same category, then by popularity
        case((MarketplaceListing.category_id == listing.category_id, 1), else_=2),
        MarketplaceListing.install_count.desc()
    ).limit(limit).all()
    
    return [format_listing(l) for l in similar]
```

---

## 5. Public API (12 tasks)

### TASK-P3-067: API Key Data Model
**Category:** Public API  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** None  
**Description:**
Create data model for API keys with scopes and rate limits.

**Acceptance Criteria:**
- [ ] Create `api_keys` table
- [ ] Store: key hash (not plaintext), name, scopes, rate limits
- [ ] Track: created_at, last_used_at, usage_count
- [ ] Support key revocation
- [ ] Per-key custom rate limits (future)

**Security Considerations:**
- CRITICAL: Never store API keys in plaintext
- Hash keys using SHA-256 before storage
- Only show key once on creation
- Prefix keys for easy identification: `hap_`

**Technical Notes:**
```python
# app/models/api_key.py

import hashlib
import secrets

class APIKey(Base):
    __tablename__ = "api_keys"
    
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID, ForeignKey("users.id"), nullable=False)
    
    name = Column(String, nullable=False)  # User-defined name
    key_hash = Column(String, unique=True, nullable=False)  # SHA-256 hash
    key_prefix = Column(String, nullable=False)  # First 8 chars for display
    
    scopes = Column(ARRAY(String), default=[])  # chat, files, agents, etc.
    
    # Rate limits (requests per day)
    rate_limit = Column(Integer, default=1000)
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Tracking
    created_at = Column(DateTime, default=datetime.utcnow)
    last_used_at = Column(DateTime)
    usage_count = Column(Integer, default=0)
    
    # Relationships
    user = relationship("User")
    
    @staticmethod
    def generate_key() -> tuple[str, str]:
        """Generate new API key and its hash."""
        raw_key = f"hap_{secrets.token_urlsafe(32)}"
        key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
        key_prefix = raw_key[:12]  # hap_XXXXXXXX
        return raw_key, key_hash, key_prefix
    
    @staticmethod
    def hash_key(raw_key: str) -> str:
        """Hash a raw API key for lookup."""
        return hashlib.sha256(raw_key.encode()).hexdigest()
```

---

### TASK-P3-068: API Key Generation & Management
**Category:** Public API  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-067  
**Description:**
Create API endpoints for users to create and manage their API keys.

**Acceptance Criteria:**
- [ ] `POST /api/api-keys` - Create new key (return key ONCE)
- [ ] `GET /api/api-keys` - List user's keys (no key values)
- [ ] `DELETE /api/api-keys/:id` - Revoke key
- [ ] `PATCH /api/api-keys/:id` - Update name/scopes
- [ ] Limit: 5 keys per user (Pro plan)

**Security Considerations:**
- CRITICAL: Return raw key only on creation (never again)
- Require re-authentication for key creation
- Log all key management actions
- Only Pro/Team plans can create API keys

**Technical Notes:**
```python
@router.post("/api-keys")
async def create_api_key(
    data: APIKeyCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Check permission
    if user.plan not in [UserPlan.PRO, UserPlan.TEAM]:
        raise HTTPException(403, "API access requires Pro or Team plan")
    
    # Check limit
    existing_count = db.query(APIKey).filter(
        APIKey.user_id == user.id,
        APIKey.is_active == True
    ).count()
    
    if existing_count >= 5:
        raise HTTPException(400, "Maximum 5 API keys allowed")
    
    # Generate key
    raw_key, key_hash, key_prefix = APIKey.generate_key()
    
    # Create record
    api_key = APIKey(
        user_id=user.id,
        name=data.name,
        key_hash=key_hash,
        key_prefix=key_prefix,
        scopes=data.scopes or ["chat", "files", "agents"]
    )
    db.add(api_key)
    db.commit()
    
    # Log
    log_api_key_action(user.id, api_key.id, "created")
    
    # Return key ONCE (never stored in plaintext)
    return {
        "id": api_key.id,
        "name": api_key.name,
        "key": raw_key,  # Only returned once!
        "scopes": api_key.scopes,
        "created_at": api_key.created_at,
        "warning": "Save this key now. You won't be able to see it again."
    }

@router.get("/api-keys")
async def list_api_keys(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    keys = db.query(APIKey).filter(
        APIKey.user_id == user.id,
        APIKey.is_active == True
    ).all()
    
    return [
        {
            "id": k.id,
            "name": k.name,
            "key_prefix": k.key_prefix + "...",  # Show prefix only
            "scopes": k.scopes,
            "created_at": k.created_at,
            "last_used_at": k.last_used_at,
            "usage_count": k.usage_count
        }
        for k in keys
    ]

@router.delete("/api-keys/{key_id}")
async def revoke_api_key(
    key_id: UUID,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    api_key = db.query(APIKey).filter(
        APIKey.id == key_id,
        APIKey.user_id == user.id
    ).first()
    
    if not api_key:
        raise HTTPException(404, "API key not found")
    
    api_key.is_active = False
    db.commit()
    
    log_api_key_action(user.id, key_id, "revoked")
    
    return {"success": True}
```

---

### TASK-P3-069: API Key Authentication Middleware
**Category:** Public API  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-067  
**Description:**
Create middleware to authenticate requests using API keys.

**Acceptance Criteria:**
- [ ] Accept key via `Authorization: Bearer hap_xxx` header
- [ ] Hash and lookup key in database
- [ ] Verify key is active and not rate-limited
- [ ] Inject user context into request
- [ ] Return 401 for invalid keys
- [ ] Update last_used_at and usage_count

**Security Considerations:**
- Use constant-time comparison for key lookup
- Don't leak whether key exists vs invalid
- Log all authentication attempts
- Cache valid keys briefly (5 min)

**Technical Notes:**
```python
# app/api/deps.py

from fastapi import Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

api_key_security = HTTPBearer(auto_error=False)

async def get_api_key_user(
    credentials: HTTPAuthorizationCredentials = Security(api_key_security),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Authenticate via API key and return user."""
    
    if not credentials:
        return None
    
    token = credentials.credentials
    
    # Must start with hap_
    if not token.startswith("hap_"):
        raise HTTPException(401, "Invalid API key format")
    
    # Hash the key
    key_hash = APIKey.hash_key(token)
    
    # Try cache first
    cached_user_id = await redis.get(f"api_key:{key_hash}")
    if cached_user_id:
        user = db.query(User).get(UUID(cached_user_id))
        if user:
            return user
    
    # Lookup in database
    api_key = db.query(APIKey).filter(
        APIKey.key_hash == key_hash,
        APIKey.is_active == True
    ).first()
    
    if not api_key:
        raise HTTPException(401, "Invalid or revoked API key")
    
    # Check rate limit
    today_usage = await get_daily_usage(api_key.id)
    if today_usage >= api_key.rate_limit:
        raise HTTPException(429, "API rate limit exceeded")
    
    # Update usage
    api_key.last_used_at = datetime.utcnow()
    api_key.usage_count += 1
    db.commit()
    
    # Cache for 5 minutes
    await redis.setex(f"api_key:{key_hash}", 300, str(api_key.user_id))
    
    # Get user
    user = db.query(User).get(api_key.user_id)
    
    return user

async def get_current_user_or_api_key(
    jwt_user: Optional[User] = Depends(get_current_user_optional),
    api_key_user: Optional[User] = Depends(get_api_key_user)
) -> User:
    """Accept either JWT or API key authentication."""
    
    user = jwt_user or api_key_user
    
    if not user:
        raise HTTPException(401, "Authentication required")
    
    return user
```

---

### TASK-P3-070: Rate Limiting System
**Category:** Public API  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 5 hours  
**Dependencies:** TASK-P3-069  
**Description:**
Implement per-key rate limiting with sliding window algorithm.

**Acceptance Criteria:**
- [ ] Default limits: 1000 requests/day (Pro), 5000/day (Team)
- [ ] Sliding window rate limiting (not fixed)
- [ ] Return rate limit headers (X-RateLimit-*)
- [ ] Per-endpoint rate limits (chat: lower, list: higher)
- [ ] Return 429 with retry-after header

**Security Considerations:**
- Prevent burst attacks
- Log rate limit violations
- Alert on excessive violations
- Don't leak information about limits

**Technical Notes:**
```python
# app/core/rate_limiting.py

from datetime import datetime, timedelta
import redis.asyncio as redis

class SlidingWindowRateLimiter:
    """Sliding window rate limiter using Redis."""
    
    def __init__(self, redis_client: redis.Redis):
        self.redis = redis_client
    
    async def check_rate_limit(
        self,
        key: str,
        limit: int,
        window_seconds: int = 86400  # 24 hours
    ) -> tuple[bool, dict]:
        """
        Check if request is within rate limit.
        Returns: (allowed, rate_limit_info)
        """
        now = datetime.utcnow()
        window_start = now - timedelta(seconds=window_seconds)
        
        # Use sorted set with timestamp as score
        pipe = self.redis.pipeline()
        
        # Remove old entries
        pipe.zremrangebyscore(key, 0, window_start.timestamp())
        
        # Count current requests
        pipe.zcard(key)
        
        # Add current request
        pipe.zadd(key, {str(now.timestamp()): now.timestamp()})
        
        # Set expiry
        pipe.expire(key, window_seconds)
        
        results = await pipe.execute()
        current_count = results[1]
        
        remaining = max(0, limit - current_count - 1)
        reset_time = int((now + timedelta(seconds=window_seconds)).timestamp())
        
        rate_limit_info = {
            "limit": limit,
            "remaining": remaining,
            "reset": reset_time
        }
        
        if current_count >= limit:
            return False, rate_limit_info
        
        return True, rate_limit_info

# Middleware
@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    # Skip non-API routes
    if not request.url.path.startswith("/v1/"):
        return await call_next(request)
    
    # Get API key from header
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer hap_"):
        return await call_next(request)
    
    api_key_token = auth_header.split(" ")[1]
    key_hash = APIKey.hash_key(api_key_token)
    
    # Get rate limit
    limiter = SlidingWindowRateLimiter(redis)
    allowed, info = await limiter.check_rate_limit(
        f"rate_limit:{key_hash}",
        limit=1000  # Default, could be per-key
    )
    
    if not allowed:
        response = JSONResponse(
            status_code=429,
            content={"error": "Rate limit exceeded", "retry_after": info["reset"] - int(time.time())}
        )
        response.headers["X-RateLimit-Limit"] = str(info["limit"])
        response.headers["X-RateLimit-Remaining"] = "0"
        response.headers["X-RateLimit-Reset"] = str(info["reset"])
        response.headers["Retry-After"] = str(info["reset"] - int(time.time()))
        return response
    
    response = await call_next(request)
    
    # Add rate limit headers
    response.headers["X-RateLimit-Limit"] = str(info["limit"])
    response.headers["X-RateLimit-Remaining"] = str(info["remaining"])
    response.headers["X-RateLimit-Reset"] = str(info["reset"])
    
    return response
```

---

### TASK-P3-071: Public API Endpoints
**Category:** Public API  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 6 hours  
**Dependencies:** TASK-P3-069  
**Description:**
Create versioned public API endpoints for external developers.

**Acceptance Criteria:**
- [ ] `POST /v1/chat/completions` - Send message to agent (streaming)
- [ ] `GET /v1/agents` - List user's agents
- [ ] `GET /v1/agents/:id` - Get agent details
- [ ] `POST /v1/files/upload` - Upload file
- [ ] `GET /v1/files` - List files
- [ ] Consistent error format
- [ ] OpenAPI spec generation

**Security Considerations:**
- Validate all inputs
- Return standardized error responses
- Don't expose internal errors
- Scope-based access control

**Technical Notes:**
```python
# app/api/v1/public/__init__.py

from fastapi import APIRouter

router = APIRouter(prefix="/v1", tags=["Public API"])

# Include all public endpoints
from .chat import router as chat_router
from .agents import router as agents_router
from .files import router as files_router

router.include_router(chat_router)
router.include_router(agents_router)
router.include_router(files_router)

# app/api/v1/public/chat.py

@router.post("/chat/completions")
async def create_chat_completion(
    request: ChatCompletionRequest,
    user: User = Depends(get_current_user_or_api_key),
    db: Session = Depends(get_db)
):
    """
    Send a message to an agent and receive a response.
    
    Supports streaming via `stream: true` parameter.
    
    Example:
    ```
    POST /v1/chat/completions
    {
        "agent_id": "uuid",
        "messages": [
            {"role": "user", "content": "Hello"}
        ],
        "stream": false
    }
    ```
    """
    # Verify agent access
    agent = verify_agent_access(request.agent_id, user.id, db)
    
    # Create session if needed
    session = get_or_create_session(user.id, agent.id, db)
    
    if request.stream:
        return StreamingResponse(
            stream_chat_response(session.id, request.messages[-1].content, user.id),
            media_type="text/event-stream"
        )
    else:
        result = await chat_service.send_message(
            session.id,
            request.messages[-1].content,
            user.id
        )
        return {
            "id": str(uuid.uuid4()),
            "object": "chat.completion",
            "created": int(time.time()),
            "agent_id": str(agent.id),
            "choices": [{
                "index": 0,
                "message": {
                    "role": "assistant",
                    "content": result.content
                },
                "finish_reason": "stop"
            }],
            "usage": {
                "prompt_tokens": result.input_tokens,
                "completion_tokens": result.output_tokens,
                "total_tokens": result.input_tokens + result.output_tokens
            }
        }

# app/api/v1/public/agents.py

@router.get("/agents")
async def list_agents(
    workspace_id: Optional[UUID] = None,
    user: User = Depends(get_current_user_or_api_key)
):
    """List all agents accessible by the user."""
    agents = agent_service.list_agents(user.id, workspace_id)
    
    return {
        "object": "list",
        "data": [format_agent(a) for a in agents]
    }

@router.get("/agents/{agent_id}")
async def get_agent(
    agent_id: UUID,
    user: User = Depends(get_current_user_or_api_key)
):
    """Get details of a specific agent."""
    agent = verify_agent_access(agent_id, user.id)
    return format_agent(agent)
```

---

### TASK-P3-072: API Documentation (OpenAPI)
**Category:** Public API  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-071  
**Description:**
Generate comprehensive API documentation using OpenAPI spec.

**Acceptance Criteria:**
- [ ] Auto-generate OpenAPI spec from endpoints
- [ ] Custom descriptions and examples
- [ ] Authentication documentation
- [ ] Error codes documentation
- [ ] Rate limit documentation
- [ ] Interactive API explorer (Swagger UI)

**Security Considerations:**
- Don't expose internal endpoints
- Mask example API keys
- Document security best practices

**Technical Notes:**
```python
# app/main.py

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

app = FastAPI(
    title="AgentForge API",
    description="""
# AgentForge Public API

Build AI-powered applications with your custom agents.

## Authentication

All API requests require authentication via API key:

```
Authorization: Bearer hap_your_api_key_here
```

Get your API key from the [dashboard](https://agentforge.com/settings/api-keys).

## Rate Limits

| Plan | Requests/Day |
|------|--------------|
| Pro | 1,000 |
| Team | 5,000 |

Rate limit headers are included in all responses:
- `X-RateLimit-Limit`: Maximum requests per day
- `X-RateLimit-Remaining`: Requests remaining
- `X-RateLimit-Reset`: Unix timestamp when limit resets

## Errors

All errors follow this format:
```json
{
  "error": {
    "code": "invalid_request",
    "message": "Description of the error",
    "details": {}
  }
}
```
""",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title="AgentForge API",
        version="1.0.0",
        description=app.description,
        routes=app.routes,
    )
    
    # Add security scheme
    openapi_schema["components"]["securitySchemes"] = {
        "APIKeyAuth": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "API Key",
            "description": "API key starting with 'hap_'"
        }
    }
    
    # Apply security globally
    openapi_schema["security"] = [{"APIKeyAuth": []}]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi
```

---

### TASK-P3-073: API Key Management UI
**Category:** Public API  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-068  
**Description:**
Create UI for users to create and manage API keys.

**Acceptance Criteria:**
- [ ] List existing keys (masked)
- [ ] Create new key button
- [ ] Show key once modal (with copy button)
- [ ] Revoke key action
- [ ] Show usage stats per key
- [ ] Scopes selection

**Security Considerations:**
- Show key only once after creation
- Confirm before revoking
- Warn about security best practices

**Technical Notes:**
```tsx
// pages/APIKeysPage.tsx

const APIKeysPage = () => {
  const { data: keys, refetch } = useAPIKeys();
  const [newKey, setNewKey] = useState<string | null>(null);
  
  const createKey = async () => {
    const result = await apiClient.post('/api-keys', {
      name: `API Key ${keys.length + 1}`,
      scopes: ['chat', 'files', 'agents']
    });
    setNewKey(result.key);  // Show once!
    refetch();
  };
  
  return (
    <SettingsPage>
      <Header>
        <Title>API Keys</Title>
        <Button onClick={createKey}>Create New Key</Button>
      </Header>
      
      <Alert variant="info">
        API keys allow external applications to access your agents and data.
        Keep your keys secure and never share them publicly.
      </Alert>
      
      <Table>
        <thead>
          <tr>
            <th>Name</th>
            <th>Key</th>
            <th>Created</th>
            <th>Last Used</th>
            <th>Usage</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {keys?.map(key => (
            <tr key={key.id}>
              <td>
                <EditableText
                  value={key.name}
                  onSave={(name) => updateKey(key.id, { name })}
                />
              </td>
              <td>
                <Code>{key.key_prefix}...</Code>
              </td>
              <td>{formatDate(key.created_at)}</td>
              <td>{key.last_used_at ? formatDate(key.last_used_at) : 'Never'}</td>
              <td>{key.usage_count.toLocaleString()} requests</td>
              <td>
                <IconButton
                  icon="trash"
                  variant="danger"
                  onClick={() => revokeKey(key.id)}
                />
              </td>
            </tr>
          ))}
        </tbody>
      </Table>
      
      {/* Show key once modal */}
      <Modal open={!!newKey} onClose={() => setNewKey(null)}>
        <ModalHeader>
          <Icon name="key" />
          API Key Created
        </ModalHeader>
        <ModalBody>
          <Alert variant="warning">
            ⚠️ Copy this key now! You won't be able to see it again.
          </Alert>
          <CodeBlock copyable>
            {newKey}
          </CodeBlock>
        </ModalBody>
        <ModalFooter>
          <Button onClick={() => copyToClipboard(newKey)}>
            Copy to Clipboard
          </Button>
          <Button variant="primary" onClick={() => setNewKey(null)}>
            Done
          </Button>
        </ModalFooter>
      </Modal>
    </SettingsPage>
  );
};
```

---

### TASK-P3-074: Webhook System
**Category:** Public API  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 6 hours  
**Dependencies:** TASK-P3-071  
**Description:**
Implement webhook system for event notifications.

**Acceptance Criteria:**
- [ ] Create `webhooks` table
- [ ] Events: message.received, file.uploaded, agent.used
- [ ] `POST /api/webhooks` - Register webhook
- [ ] Webhook signature verification (HMAC)
- [ ] Retry with exponential backoff
- [ ] Webhook logs

**Security Considerations:**
- Sign all webhook payloads with HMAC-SHA256
- Provide signature verification example
- Timeout: 10 seconds per delivery
- Disable webhook after repeated failures

**Technical Notes:**
```python
# app/models/webhook.py

class Webhook(Base):
    __tablename__ = "webhooks"
    
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID, ForeignKey("users.id"), nullable=False)
    
    url = Column(String, nullable=False)
    secret = Column(String, nullable=False)  # For HMAC signing
    events = Column(ARRAY(String), nullable=False)
    
    is_active = Column(Boolean, default=True)
    failure_count = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User")

class WebhookDelivery(Base):
    __tablename__ = "webhook_deliveries"
    
    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    webhook_id = Column(UUID, ForeignKey("webhooks.id"), nullable=False)
    
    event = Column(String, nullable=False)
    payload = Column(JSON, nullable=False)
    
    status = Column(String, default="pending")  # pending, delivered, failed
    response_code = Column(Integer)
    response_body = Column(Text)
    
    attempts = Column(Integer, default=0)
    next_retry_at = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    delivered_at = Column(DateTime)

# Webhook delivery service
class WebhookService:
    async def deliver(self, webhook_id: UUID, event: str, payload: dict):
        webhook = db.query(Webhook).get(webhook_id)
        
        # Create signature
        timestamp = str(int(time.time()))
        signature_payload = f"{timestamp}.{json.dumps(payload)}"
        signature = hmac.new(
            webhook.secret.encode(),
            signature_payload.encode(),
            hashlib.sha256
        ).hexdigest()
        
        headers = {
            "Content-Type": "application/json",
            "X-Happen-Signature": f"t={timestamp},v1={signature}",
            "X-Happen-Event": event
        }
        
        # Create delivery record
        delivery = WebhookDelivery(
            webhook_id=webhook_id,
            event=event,
            payload=payload
        )
        db.add(delivery)
        db.commit()
        
        # Send webhook
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    webhook.url,
                    json=payload,
                    headers=headers,
                    timeout=10.0
                )
            
            delivery.status = "delivered"
            delivery.response_code = response.status_code
            delivery.response_body = response.text[:1000]
            delivery.delivered_at = datetime.utcnow()
            
            # Reset failure count
            webhook.failure_count = 0
            
        except Exception as e:
            delivery.status = "failed"
            delivery.attempts += 1
            webhook.failure_count += 1
            
            # Schedule retry with exponential backoff
            if delivery.attempts < 5:
                delay = 2 ** delivery.attempts * 60  # 2, 4, 8, 16, 32 minutes
                delivery.next_retry_at = datetime.utcnow() + timedelta(seconds=delay)
            
            # Disable webhook after 10 consecutive failures
            if webhook.failure_count >= 10:
                webhook.is_active = False
        
        db.commit()
```

---

### TASK-P3-075: API Usage Dashboard
**Category:** Public API  
**Type:** Frontend  
**Priority:** P1  
**Estimate:** 5 hours  
**Dependencies:** TASK-P3-070  
**Description:**
Create dashboard showing API usage statistics.

**Acceptance Criteria:**
- [ ] Daily/weekly/monthly request counts
- [ ] Usage by endpoint
- [ ] Error rates
- [ ] Rate limit status
- [ ] Usage trend charts
- [ ] Export usage data

**Security Considerations:**
- Only show user's own usage
- Don't expose other users' data

**Technical Notes:**
```tsx
// pages/APIUsagePage.tsx

const APIUsagePage = () => {
  const [period, setPeriod] = useState<'day' | 'week' | 'month'>('week');
  const { data: usage } = useAPIUsage(period);
  
  return (
    <Page>
      <Header>
        <Title>API Usage</Title>
        <PeriodSelect value={period} onChange={setPeriod}>
          <option value="day">Last 24 Hours</option>
          <option value="week">Last 7 Days</option>
          <option value="month">Last 30 Days</option>
        </PeriodSelect>
      </Header>
      
      <StatsGrid>
        <StatCard
          title="Total Requests"
          value={usage?.total_requests}
          trend={usage?.request_trend}
        />
        <StatCard
          title="Successful"
          value={usage?.successful_requests}
          color="green"
        />
        <StatCard
          title="Rate Limited"
          value={usage?.rate_limited}
          color="yellow"
        />
        <StatCard
          title="Errors"
          value={usage?.errors}
          color="red"
        />
      </StatsGrid>
      
      <Section title="Request Volume">
        <LineChart
          data={usage?.daily_requests}
          xKey="date"
          yKey="count"
        />
      </Section>
      
      <Section title="Usage by Endpoint">
        <Table>
          <thead>
            <tr>
              <th>Endpoint</th>
              <th>Requests</th>
              <th>Avg Response Time</th>
              <th>Error Rate</th>
            </tr>
          </thead>
          <tbody>
            {usage?.by_endpoint.map(ep => (
              <tr key={ep.endpoint}>
                <td><Code>{ep.endpoint}</Code></td>
                <td>{ep.count.toLocaleString()}</td>
                <td>{ep.avg_response_ms}ms</td>
                <td>{ep.error_rate}%</td>
              </tr>
            ))}
          </tbody>
        </Table>
      </Section>
      
      <Section title="Rate Limit Status">
        <ProgressBar
          value={usage?.daily_used}
          max={usage?.daily_limit}
          label={`${usage?.daily_used} / ${usage?.daily_limit} requests today`}
        />
        <Text muted>Resets at midnight UTC</Text>
      </Section>
    </Page>
  );
};
```

---

### TASK-P3-076: SDK Generation (Python/JavaScript)
**Category:** Public API  
**Type:** Backend  
**Priority:** P2  
**Estimate:** 6 hours  
**Dependencies:** TASK-P3-072  
**Description:**
Generate client SDKs for Python and JavaScript from OpenAPI spec.

**Acceptance Criteria:**
- [ ] Python SDK with type hints
- [ ] JavaScript/TypeScript SDK
- [ ] README with installation and usage
- [ ] Publish to PyPI and npm
- [ ] Auto-generate from OpenAPI spec
- [ ] Example code

**Security Considerations:**
- Validate inputs in SDK
- Secure key storage guidance
- Don't log API keys

**Technical Notes:**
```python
# agentforge/client.py (Python SDK)

from typing import Optional, List, Dict, Any
import httpx

class HappenAI:
    """
    AgentForge Python SDK
    
    Usage:
        from agentforge import HappenAI
        
        client = HappenAI(api_key="hap_your_key")
        
        response = client.chat.completions.create(
            agent_id="uuid",
            messages=[{"role": "user", "content": "Hello"}]
        )
        print(response.choices[0].message.content)
    """
    
    def __init__(
        self,
        api_key: str,
        base_url: str = "https://api.agentforge.com/v1"
    ):
        self.api_key = api_key
        self.base_url = base_url
        self._client = httpx.Client(
            base_url=base_url,
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=30.0
        )
        
        self.chat = ChatResource(self._client)
        self.agents = AgentsResource(self._client)
        self.files = FilesResource(self._client)
    
    def close(self):
        self._client.close()

class ChatResource:
    def __init__(self, client: httpx.Client):
        self._client = client
        self.completions = ChatCompletions(client)

class ChatCompletions:
    def __init__(self, client: httpx.Client):
        self._client = client
    
    def create(
        self,
        agent_id: str,
        messages: List[Dict[str, str]],
        stream: bool = False
    ) -> ChatCompletion:
        response = self._client.post(
            "/chat/completions",
            json={
                "agent_id": agent_id,
                "messages": messages,
                "stream": stream
            }
        )
        response.raise_for_status()
        return ChatCompletion(**response.json())
```

```typescript
// agentforge-js/src/index.ts (TypeScript SDK)

export class HappenAI {
  private apiKey: string;
  private baseURL: string;
  
  chat: ChatResource;
  agents: AgentsResource;
  files: FilesResource;
  
  constructor(config: { apiKey: string; baseURL?: string }) {
    this.apiKey = config.apiKey;
    this.baseURL = config.baseURL || 'https://api.agentforge.com/v1';
    
    this.chat = new ChatResource(this);
    this.agents = new AgentsResource(this);
    this.files = new FilesResource(this);
  }
  
  async request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const response = await fetch(`${this.baseURL}${path}`, {
      ...options,
      headers: {
        'Authorization': `Bearer ${this.apiKey}`,
        'Content-Type': 'application/json',
        ...options.headers,
      },
    });
    
    if (!response.ok) {
      throw new HappenAIError(response.status, await response.json());
    }
    
    return response.json();
  }
}

// Usage:
// const client = new HappenAI({ apiKey: 'hap_xxx' });
// const completion = await client.chat.completions.create({
//   agentId: 'uuid',
//   messages: [{ role: 'user', content: 'Hello' }]
// });
```

---

### TASK-P3-077: Quota Management System
**Category:** Public API  
**Type:** Backend  
**Priority:** P1  
**Estimate:** 4 hours  
**Dependencies:** TASK-P3-070  
**Description:**
Implement quota management for different resource types.

**Acceptance Criteria:**
- [ ] Track quotas: API calls, file uploads, storage
- [ ] Per-plan limits
- [ ] Overage alerts (email at 80%, 90%, 100%)
- [ ] Soft vs hard limits
- [ ] Quota reset logic (daily/monthly)
- [ ] API to check current quotas

**Security Considerations:**
- Prevent negative quota gaming
- Log quota violations
- Alert admins on suspicious patterns

**Technical Notes:**
```python
# app/services/quota_service.py

class QuotaService:
    PLAN_QUOTAS = {
        'starter': {
            'api_calls_daily': 200,
            'file_uploads_monthly': 100,
            'storage_bytes': 2 * 1024**3,  # 2 GB
        },
        'pro': {
            'api_calls_daily': 1000,
            'file_uploads_monthly': 500,
            'storage_bytes': 10 * 1024**3,  # 10 GB
        },
        'team': {
            'api_calls_daily': 5000,
            'file_uploads_monthly': 2000,
            'storage_bytes': 50 * 1024**3,  # 50 GB
        }
    }
    
    async def check_quota(
        self,
        user_id: UUID,
        quota_type: str,
        amount: int = 1
    ) -> tuple[bool, dict]:
        """Check if user has quota available."""
        
        user = db.query(User).get(user_id)
        limits = self.PLAN_QUOTAS.get(user.plan, {})
        
        if quota_type not in limits:
            return True, {}  # No limit for this type
        
        current_usage = await self._get_current_usage(user_id, quota_type)
        limit = limits[quota_type]
        
        quota_info = {
            "type": quota_type,
            "used": current_usage,
            "limit": limit,
            "remaining": max(0, limit - current_usage),
            "percentage": round(current_usage / limit * 100, 1)
        }
        
        # Check alerts
        if quota_info["percentage"] >= 80 and not await self._alert_sent(user_id, quota_type, 80):
            await self._send_quota_alert(user_id, quota_type, 80)
        
        if current_usage + amount > limit:
            return False, quota_info
        
        return True, quota_info
    
    async def _get_current_usage(self, user_id: UUID, quota_type: str) -> int:
        if quota_type == "api_calls_daily":
            return await redis.get(f"quota:{user_id}:api_calls:{date.today()}") or 0
        
        elif quota_type == "file_uploads_monthly":
            return db.query(func.count(File.id)).filter(
                File.folder.has(Folder.workspace.has(Workspace.user_id == user_id)),
                File.created_at >= date.today().replace(day=1)
            ).scalar()
        
        elif quota_type == "storage_bytes":
            return db.query(func.sum(File.size_bytes)).filter(
                File.folder.has(Folder.workspace.has(Workspace.user_id == user_id))
            ).scalar() or 0
        
        return 0

@router.get("/quotas")
async def get_quotas(user: User = Depends(get_current_user)):
    """Get current quota usage and limits."""
    quota_service = QuotaService()
    
    quotas = {}
    for quota_type in ['api_calls_daily', 'file_uploads_monthly', 'storage_bytes']:
        _, info = await quota_service.check_quota(user.id, quota_type, 0)
        if info:
            quotas[quota_type] = info
    
    return quotas
```

---

### TASK-P3-078: API Error Handling & Responses
**Category:** Public API  
**Type:** Backend  
**Priority:** P0  
**Estimate:** 3 hours  
**Dependencies:** TASK-P3-071  
**Description:**
Implement consistent error handling and response format for public API.

**Acceptance Criteria:**
- [ ] Standardized error response format
- [ ] Error codes for common errors
- [ ] Detailed error messages (when appropriate)
- [ ] Request ID for debugging
- [ ] Don't leak internal errors
- [ ] Documentation of all error codes

**Security Considerations:**
- Never expose stack traces
- Don't reveal system information
- Log errors with request ID for debugging
- Sanitize error messages

**Technical Notes:**
```python
# app/core/exceptions.py

from fastapi import Request
from fastapi.responses import JSONResponse
from uuid import uuid4

class APIError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = 400,
        details: dict = None
    ):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or {}

# Error codes
class ErrorCode:
    INVALID_REQUEST = "invalid_request"
    AUTHENTICATION_REQUIRED = "authentication_required"
    INVALID_API_KEY = "invalid_api_key"
    RATE_LIMIT_EXCEEDED = "rate_limit_exceeded"
    QUOTA_EXCEEDED = "quota_exceeded"
    RESOURCE_NOT_FOUND = "resource_not_found"
    PERMISSION_DENIED = "permission_denied"
    VALIDATION_ERROR = "validation_error"
    INTERNAL_ERROR = "internal_error"

# Exception handler
@app.exception_handler(APIError)
async def api_error_handler(request: Request, exc: APIError):
    request_id = str(uuid4())
    
    # Log error with request ID
    logger.error(f"API Error [{request_id}]: {exc.code} - {exc.message}")
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
                "request_id": request_id
            }
        }
    )

@app.exception_handler(Exception)
async def generic_error_handler(request: Request, exc: Exception):
    request_id = str(uuid4())
    
    # Log full error
    logger.exception(f"Unhandled error [{request_id}]: {exc}")
    
    # Return generic error (don't leak details)
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": ErrorCode.INTERNAL_ERROR,
                "message": "An internal error occurred. Please try again later.",
                "request_id": request_id
            }
        }
    )

# Usage in endpoints
@router.get("/agents/{agent_id}")
async def get_agent(agent_id: UUID, user: User = Depends(get_current_user_or_api_key)):
    agent = db.query(Agent).get(agent_id)
    
    if not agent:
        raise APIError(
            code=ErrorCode.RESOURCE_NOT_FOUND,
            message=f"Agent with ID '{agent_id}' not found",
            status_code=404
        )
    
    if not has_access(user.id, agent):
        raise APIError(
            code=ErrorCode.PERMISSION_DENIED,
            message="You don't have access to this agent",
            status_code=403
        )
    
    return format_agent(agent)
```

---

## End of Phase 3 Task Breakdown

### Summary

| Category | Tasks | Estimated Hours |
|----------|-------|-----------------|
| Database Connections | 18 | 100-120 |
| SSH Execution | 18 | 110-130 |
| Team Workspaces | 15 | 85-100 |
| Agent Marketplace | 14 | 80-95 |
| Public API | 12 | 65-75 |
| **TOTAL** | **77** | **440-520** |

### Priority Breakdown

| Priority | Count | Percentage |
|----------|-------|------------|
| P0 (Critical) | 36 | 47% |
| P1 (High) | 32 | 42% |
| P2 (Medium) | 9 | 11% |

### Security-Critical Tasks (must have security review)

1. **Database:**
   - TASK-P3-002: Credential Encryption Service
   - TASK-P3-005: SQL Query Parser & Validator
   - TASK-P3-010: Query Audit Logging System
   - TASK-P3-016: Connection Encryption Verification

2. **SSH:**
   - TASK-P3-022: Command Allowlist System
   - TASK-P3-023: Command Blocklist Detection
   - TASK-P3-024: Sandbox Execution Environment
   - TASK-P3-030: SSH Command Audit Logging
   - TASK-P3-031: Emergency Kill Switch

3. **API:**
   - TASK-P3-067: API Key Data Model
   - TASK-P3-069: API Key Authentication Middleware
   - TASK-P3-074: Webhook System (signature verification)

### Implementation Order (Recommended)

**Week 11:**
- Database: TASK-P3-001 to TASK-P3-010 (foundation + security)
- SSH: TASK-P3-019 to TASK-P3-027 (foundation + approval)

**Week 12:**
- Database: TASK-P3-011 to TASK-P3-018 (UI + polish)
- SSH: TASK-P3-028 to TASK-P3-037 (execution + monitoring)

**Week 13:**
- Teams: TASK-P3-038 to TASK-P3-052 (all tasks)
- Marketplace: TASK-P3-053 to TASK-P3-058 (foundation)

**Week 14:**
- Marketplace: TASK-P3-059 to TASK-P3-066 (UI + features)
- Public API: TASK-P3-067 to TASK-P3-078 (all tasks)

---

**Document Status:** Complete  
**Created:** February 12, 2026  
**Author:** AgentForge Development Team  
**Next Steps:** 
1. Security review for Database and SSH tasks
2. Assign tasks to developers
3. Begin Week 11 sprint planning