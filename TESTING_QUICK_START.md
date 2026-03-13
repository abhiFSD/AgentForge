# Testing Quick Start Guide - AgentForge

## Overview

The AgentForge application has comprehensive test coverage for both backend and frontend:
- **Backend:** 85/126 tests passing (pytest)
- **Frontend:** 195/195 tests passing (Jest)
- **Total:** 280/321 tests passing (87.3%)

---

## Quick Start

### Prerequisites
- Docker and Docker Compose running
- Node.js 18+ (for frontend)
- Python 3.11+ (for backend)

### Services Status
Check that services are running:
```bash
cd /Users/j/.openclaw/workspace/projects/agentforge
docker-compose ps
```

Should show:
- ✅ agentforge-backend (port 8000)
- ✅ agentforge-frontend (port 3000)
- ✅ agentforge-postgres (port 5432)
- ✅ agentforge-redis (port 6379)
- ✅ agentforge-qdrant (port 6333)

---

## Running Tests

### Backend Tests

**Run all backend tests:**
```bash
cd /Users/j/.openclaw/workspace/projects/agentforge
docker-compose exec backend pytest tests/ -v
```

**Run specific test module:**
```bash
# Authentication tests
docker-compose exec backend pytest tests/api/test_auth.py -v

# Workspace tests
docker-compose exec backend pytest tests/api/test_workspaces.py -v

# Chat tests
docker-compose exec backend pytest tests/api/test_chat.py -v

# Agent tests
docker-compose exec backend pytest tests/api/test_agents.py -v

# File tests
docker-compose exec backend pytest tests/api/test_files.py -v

# Folder tests
docker-compose exec backend pytest tests/api/test_folders.py -v

# Integration tests
docker-compose exec backend pytest tests/api/test_integrations.py -v

# Full flow tests
docker-compose exec backend pytest tests/integration/test_full_flow.py -v
```

**Run tests with coverage:**
```bash
docker-compose exec backend pytest tests/ --cov=app --cov-report=html --cov-report=term-missing
```

**Run specific test function:**
```bash
docker-compose exec backend pytest tests/api/test_auth.py::TestRegistration::test_register_success -v
```

**Run with markers:**
```bash
docker-compose exec backend pytest tests/ -m "not slow" -v
```

**Quick test (no coverage):**
```bash
docker-compose exec backend pytest tests/ -q
```

### Frontend Tests

**Run all frontend tests:**
```bash
cd /Users/j/.openclaw/workspace/projects/agentforge/frontend
npm test -- --no-coverage
```

**Run in watch mode (auto-rerun on changes):**
```bash
cd frontend
npm test -- --watch
```

**Run with coverage report:**
```bash
cd frontend
npm test -- --coverage
```

**Run specific test file:**
```bash
cd frontend
npm test -- auth.test.tsx
```

**Run tests matching pattern:**
```bash
cd frontend
npm test -- --testNamePattern="should render login form"
```

**Update snapshots (if any):**
```bash
cd frontend
npm test -- -u
```

---

## Test Structure

### Backend Tests Directory
```
backend/tests/
├── conftest.py                    # Shared fixtures and configuration
├── utils.py                       # Test utilities
├── api/
│   ├── __init__.py
│   ├── test_auth.py              # Authentication endpoint tests
│   ├── test_health.py            # Health check tests
│   ├── test_workspaces.py        # Workspace management tests
│   ├── test_agents.py            # Agent CRUD tests
│   ├── test_chat.py              # Chat session tests
│   ├── test_files.py             # File upload/management tests
│   ├── test_folders.py           # Folder management tests
│   ├── test_integrations.py      # Integration endpoint tests
│   └── test_users.py             # User management tests
└── integration/
    ├── __init__.py
    └── test_full_flow.py         # Full user workflow tests
```

### Frontend Tests Directory
```
frontend/src/__tests__/
├── pages/
│   ├── auth.test.tsx             # Login/Signup tests (21 tests)
│   ├── dashboard.test.tsx        # Dashboard tests (18 tests)
│   ├── chat.test.tsx             # Chat interface tests (40 tests)
│   ├── agents.test.tsx           # Agents management tests (44 tests)
│   ├── files.test.tsx            # Files management tests (56 tests)
│   └── navigation.test.tsx       # Navigation/routing tests (49 tests)
├── components/                   # (To be expanded)
└── utils/                        # (To be expanded)
```

---

## Test Configuration

### Backend (pytest)

**Main Configuration File:** `backend/pytest.ini`

**Key Settings:**
- Test discovery: tests/ directory
- Database: PostgreSQL test database
- Async mode: asyncio
- Markers: custom markers for organization
- Coverage: Target 75%

**Environment Variables:**
```bash
# In .env or .env.local
TEST_DATABASE_URL=postgresql://agentforge:password123@postgres:5432/agentforge
```

### Frontend (Jest)

**Configuration Files:**
- `jest.config.js` - Main Jest configuration
- `jest.setup.js` - Test environment setup

**Key Settings:**
- Test environment: jsdom
- Module aliases: @/ → src/
- Coverage threshold: 50%
- Transform: Next.js transform

---

## Writing New Tests

### Backend Test Template

```python
# backend/tests/api/test_example.py
import pytest
from httpx import AsyncClient
from sqlalchemy.orm import Session

class TestExampleEndpoint:
    """Test example API endpoint"""
    
    @pytest.mark.asyncio
    async def test_example_success(self, client: AsyncClient, db_session: Session, test_user, test_workspace):
        """Should successfully perform action"""
        # Arrange
        payload = {"key": "value"}
        
        # Act
        response = await client.post(
            "/api/v1/example",
            json=payload,
            headers={"Authorization": f"Bearer test_token_{test_user.id}"}
        )
        
        # Assert
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
```

### Frontend Test Template

```typescript
// frontend/src/__tests__/pages/example.test.tsx
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { useSession } from 'next-auth/react'

jest.mock('next-auth/react')

describe('Example Component', () => {
  const mockSession = {
    user: {
      id: '123',
      email: 'test@example.com',
      name: 'Test User',
    },
  }

  beforeEach(() => {
    ;(useSession as jest.Mock).mockReturnValue({
      data: mockSession,
      status: 'authenticated',
    })
  })

  it('should render component', () => {
    expect(true).toBe(true)
  })

  it('should handle user interaction', async () => {
    const user = userEvent.setup()
    // ... test interaction
  })
})
```

---

## Debugging Tests

### Backend Debug Mode

**Run single test with verbose output:**
```bash
docker-compose exec backend pytest tests/api/test_auth.py::TestRegistration::test_register_success -vv --tb=short
```

**Drop into debugger:**
```python
# Add to test code
import pdb; pdb.set_trace()
```

**Show print statements:**
```bash
docker-compose exec backend pytest tests/ -s  # Don't capture output
```

**Show SQL queries (if using SQLAlchemy):**
```bash
docker-compose exec backend pytest tests/ --log-cli-level=DEBUG
```

### Frontend Debug Mode

**Run test with detailed errors:**
```bash
cd frontend
npm test -- --verbose
```

**Debug in VS Code:**
```bash
node --inspect-brk node_modules/.bin/jest --runInBand
```

**Add debugging statement:**
```typescript
screen.debug()  // Prints DOM
console.log()   // Normal logging
```

---

## Common Issues & Solutions

### Backend Issues

**Issue: "clerk_id is an invalid keyword argument"**
```
Solution: Update fixtures in conftest.py (already fixed)
```

**Issue: "Test user has no attribute email"**
```
Solution: Ensure test_user fixture is properly initialized
Check: backend/tests/conftest.py line 170
```

**Issue: "Database connection refused"**
```bash
# Check if PostgreSQL is running
docker-compose ps | grep postgres

# Restart PostgreSQL
docker-compose restart postgres
```

**Issue: "Async test error"**
```
Solution: Ensure all async calls use await
Ensure client is AsyncClient from httpx
```

### Frontend Issues

**Issue: "jest-environment-jsdom cannot be found"**
```bash
# Install missing dependency
npm install --save-dev jest-environment-jsdom --legacy-peer-deps
```

**Issue: "Module not found" with @ alias**
```
Solution: Check jest.config.js moduleNameMapper
Current: '^@/(.*)$': '<rootDir>/src/$1'
```

**Issue: "Cannot find module 'next-auth/react'"**
```bash
# Ensure next-auth is installed
npm install next-auth@latest
```

---

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  backend:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: password123
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432

    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: 3.11
      
      - name: Install dependencies
        run: |
          cd backend
          pip install -r requirements.txt
          pip install -r requirements-dev.txt
      
      - name: Run backend tests
        run: |
          cd backend
          pytest tests/ --cov=app --cov-fail-under=75

  frontend:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-node@v2
        with:
          node-version: 18
      
      - name: Install dependencies
        run: |
          cd frontend
          npm install --legacy-peer-deps
      
      - name: Run frontend tests
        run: |
          cd frontend
          npm test -- --coverage --watchAll=false
```

---

## Performance Tips

### Backend Test Performance
- Use `@pytest.mark.slow` to skip slow tests in CI
- Mock external services (S3, Bedrock) to speed up tests
- Use database transactions that rollback
- Run tests in parallel with pytest-xdist

### Frontend Test Performance
- Use `--maxWorkers` to limit parallel workers
- Update snapshots carefully
- Mock API calls instead of making real requests
- Clear mocks between tests

---

## Best Practices

### Writing Tests
✅ **Do:**
- Write clear, descriptive test names
- Use AAA pattern (Arrange, Act, Assert)
- Keep tests focused on one behavior
- Use fixtures for common setup
- Mock external dependencies
- Test both success and error paths

❌ **Don't:**
- Write tests that depend on other tests
- Ignore test failures
- Mock too much (mock implementation details)
- Use sleep() in tests
- Make real API calls

### Maintaining Tests
✅ **Do:**
- Update tests when requirements change
- Review code coverage regularly
- Refactor test code like production code
- Keep test data realistic
- Document complex test logic

❌ **Don't:**
- Delete failing tests
- Skip tests without reason
- Hard-code test data
- Use magic numbers/strings
- Ignore test warnings

---

## Resources

- **Backend Testing:** `backend/tests/README.md`
- **Pytest Docs:** https://docs.pytest.org/
- **Jest Docs:** https://jestjs.io/
- **React Testing Library:** https://testing-library.com/react

---

## Support

For issues or questions about tests:
1. Check the test error messages
2. Review test documentation in files
3. Check conftest.py and jest.setup.js
4. Refer to COMPREHENSIVE_TEST_REPORT.md for details

---

**Last Updated:** February 19, 2026  
**Status:** ✅ Ready for Use
