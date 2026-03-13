# AgentForge Backend - Testing Guide

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements-dev.txt
```

### 2. Run All Tests
```bash
# Using the test runner script
./scripts/run_tests.sh

# Or directly with pytest
pytest tests/ -v
```

### 3. Check Coverage
```bash
./scripts/run_tests.sh coverage
open htmlcov/index.html
```

---

## Test Structure

```
tests/
├── __init__.py
├── conftest.py                 # Pytest fixtures and configuration
├── utils.py                    # Test helper functions
├── api/                        # API endpoint tests
│   ├── test_health.py         # Health check tests (4 tests)
│   ├── test_workspaces.py     # Workspace CRUD (11 tests)
│   ├── test_folders.py        # Folder CRUD (11 tests)
│   ├── test_files.py          # File operations (11 tests)
│   ├── test_agents.py         # Agent management (13 tests)
│   └── test_chat.py           # Chat & messaging (13 tests)
└── integration/                # Integration/E2E tests
    └── test_full_flow.py      # Complete user flows (2 tests)
```

**Total: 65+ tests**

---

## Running Tests

### All Tests
```bash
./scripts/run_tests.sh all
```

### By Category
```bash
# API tests only
pytest tests/api/ -v

# Integration tests only
pytest tests/integration/ -v

# Specific test file
pytest tests/api/test_chat.py -v

# Specific test function
pytest tests/api/test_chat.py::TestChatEndpoints::test_send_message_general_chat -v
```

### By Marker
```bash
# Unit tests only
pytest -m unit

# Integration tests
pytest -m integration

# E2E tests
pytest -m e2e

# Fast tests (exclude slow)
pytest -m "not slow"

# Chat-related tests
pytest -m chat

# RAG tests
pytest -m rag
```

### With Coverage
```bash
# Generate coverage report
./scripts/run_tests.sh coverage

# View coverage in terminal
pytest --cov=app --cov-report=term-missing

# Generate HTML report
pytest --cov=app --cov-report=html
open htmlcov/index.html
```

### Watch Mode
```bash
# Automatically re-run tests on file changes
./scripts/run_tests.sh watch
```

### Clean Artifacts
```bash
./scripts/run_tests.sh clean
```

---

## Test Fixtures

### User Fixtures

```python
def test_example(test_user):
    # test_user is a Starter plan user
    assert test_user.plan == PlanType.STARTER

def test_with_free_user(free_user):
    # free_user has Free plan (20 messages/day)
    assert free_user.plan == PlanType.FREE

def test_with_pro_user(pro_user):
    # pro_user has Pro plan (unlimited)
    assert pro_user.plan == PlanType.PRO

def test_permissions(test_user, other_user):
    # other_user for testing unauthorized access
    pass
```

### Resource Fixtures

```python
def test_workspace(test_workspace):
    # Pre-created workspace
    assert test_workspace.name == "Test Workspace"

def test_folder(test_folder):
    # Pre-created folder in test_workspace
    assert test_folder.name == "Invoices"

def test_file(test_file):
    # Pre-created file with vector_status=READY
    assert test_file.vector_status == VectorStatus.READY
```

### HTTP Client

```python
async def test_api(client, auth_headers):
    # client is AsyncClient with test database
    # auth_headers contains valid JWT for test_user
    
    response = await client.get(
        "/api/v1/workspaces",
        headers=auth_headers
    )
    assert response.status_code == 200
```

### Mock Services

```python
def test_with_mocks(mock_s3, mock_qdrant, mock_bedrock):
    # All external services are mocked
    
    mock_s3.upload_fileobj.return_value = None
    mock_qdrant.search.return_value = [mock_result]
    mock_bedrock.stream_chat.return_value = async_stream()
```

---

## Writing New Tests

### Basic Test Structure

```python
import pytest
from httpx import AsyncClient

class TestMyFeature:
    """Test suite for my feature"""
    
    @pytest.mark.asyncio
    async def test_feature_works(self, client, auth_headers, override_auth, test_user):
        """Should do something correctly"""
        # Arrange
        override_auth()  # Enable auth for this test
        payload = {"name": "Test"}
        
        # Act
        response = await client.post(
            "/api/v1/my-endpoint",
            json=payload,
            headers=auth_headers
        )
        
        # Assert
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test"
```

### Testing Error Cases

```python
@pytest.mark.asyncio
async def test_validation_error(self, client, auth_headers):
    """Should reject invalid input"""
    payload = {"name": ""}  # Invalid
    
    response = await client.post(
        "/api/v1/workspaces",
        json=payload,
        headers=auth_headers
    )
    
    assert response.status_code == 422
```

### Testing Permissions

```python
@pytest.mark.asyncio
async def test_unauthorized_access(
    self, client, auth_headers, override_auth, test_user, other_user_workspace
):
    """Should prevent access to other user's resources"""
    override_auth()
    
    response = await client.get(
        f"/api/v1/workspaces/{other_user_workspace.id}",
        headers=auth_headers
    )
    
    assert response.status_code == 403
```

### Testing Async Operations

```python
@pytest.mark.asyncio
async def test_streaming(self, client, auth_headers, mock_bedrock):
    """Should stream response chunks"""
    
    # Mock streaming response
    async def mock_stream():
        yield {"type": "content", "data": "Hello"}
        yield {"type": "done", "data": {}}
    
    mock_bedrock.stream_chat.return_value = mock_stream()
    
    # Test implementation...
```

---

## Test Utilities

### Helper Functions

```python
from tests.utils import (
    create_test_file,
    assert_valid_uuid,
    assert_valid_datetime,
    assert_response_schema,
    create_large_file_content
)

def test_with_helpers():
    # Create test file for upload
    file = create_test_file("test.pdf", b"content")
    
    # Validate UUID
    assert_valid_uuid(response["id"])
    
    # Validate datetime
    assert_valid_datetime(response["created_at"])
    
    # Validate schema
    assert_response_schema(response, ["id", "name", "created_at"])
```

---

## Markers

Add markers to categorize tests:

```python
@pytest.mark.unit
def test_pure_function():
    """Unit test - fast, no external dependencies"""
    pass

@pytest.mark.integration
def test_with_database():
    """Integration test - uses database"""
    pass

@pytest.mark.e2e
def test_full_flow():
    """End-to-end test - complete user journey"""
    pass

@pytest.mark.slow
def test_long_running():
    """Slow test - skip in fast mode"""
    pass

@pytest.mark.chat
def test_chat_feature():
    """Chat-related test"""
    pass
```

Run specific markers:
```bash
pytest -m unit        # Only unit tests
pytest -m integration # Only integration tests
pytest -m "not slow"  # Exclude slow tests
```

---

## Best Practices

### 1. Use AAA Pattern
```python
def test_example():
    # Arrange
    data = {"name": "Test"}
    
    # Act
    result = process(data)
    
    # Assert
    assert result.success
```

### 2. Test One Thing
```python
# Good - tests one specific behavior
def test_create_workspace_with_valid_name():
    pass

# Bad - tests multiple things
def test_workspace_crud():
    # Creates, updates, deletes in one test
    pass
```

### 3. Use Descriptive Names
```python
# Good
def test_should_reject_empty_workspace_name():
    pass

# Bad
def test_workspace():
    pass
```

### 4. Clean Up After Tests
Fixtures automatically clean up, but if you create resources manually:

```python
@pytest.fixture
def my_resource(db_session):
    resource = create_resource()
    yield resource
    # Cleanup happens here
    delete_resource(resource)
```

### 5. Mock External Services
Never call real external services in tests:

```python
# Good - uses mock
def test_with_mock(mock_s3):
    mock_s3.upload.return_value = {"key": "test.pdf"}
    # Test uses mock

# Bad - calls real S3
def test_without_mock():
    s3_client.upload()  # Real API call!
```

---

## Debugging Tests

### Run Single Test with Verbose Output
```bash
pytest tests/api/test_chat.py::TestChatEndpoints::test_send_message -vv
```

### Show Print Statements
```bash
pytest -s tests/api/test_chat.py
```

### Drop into Debugger on Failure
```bash
pytest --pdb tests/api/test_chat.py
```

### Show Local Variables on Failure
```bash
pytest --showlocals tests/api/test_chat.py
```

---

## CI/CD Integration

### GitHub Actions Example
```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: pip install -r requirements-dev.txt
      - name: Run tests
        run: ./scripts/run_tests.sh coverage
      - name: Upload coverage
        uses: codecov/codecov-action@v2
```

---

## Troubleshooting

### Tests Fail with Import Errors
```bash
# Make sure you're in the correct directory
cd projects/agentforge/backend

# Install dependencies
pip install -r requirements-dev.txt

# Add current directory to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Database Errors
Tests use SQLite in-memory database. If you see errors:
- Check that `conftest.py` is in the `tests/` directory
- Verify all models are imported in `app/db/base.py`

### Async Test Errors
Make sure test functions are marked with `@pytest.mark.asyncio`:
```python
@pytest.mark.asyncio
async def test_async_function():
    pass
```

### Mock Not Working
Check that mocks are properly injected:
```python
def test_with_mock(mock_s3):  # ✅ Fixture injected
    mock_s3.upload.return_value = "success"
```

---

## Coverage Goals

Current coverage target: **75% minimum**

Check coverage:
```bash
pytest --cov=app --cov-report=term-missing
```

Coverage report shows:
- **Statements**: Total lines of code
- **Missing**: Lines not covered by tests
- **Coverage %**: Percentage covered

Aim for:
- ✅ 80%+ for services
- ✅ 90%+ for API endpoints
- ✅ 80%+ for utilities
- ✅ 70%+ for components

---

## Performance

### Fast Test Suite
- Unit tests: < 0.1s each
- API tests: < 0.5s each
- Integration tests: < 5s each
- Full suite: < 30s

### Speed Tips
1. Use SQLite in-memory (faster than PostgreSQL for tests)
2. Mock external services (avoid network calls)
3. Run in parallel: `pytest -n auto` (requires pytest-xdist)
4. Skip slow tests: `pytest -m "not slow"`

---

## Need Help?

1. Check existing tests for examples
2. Review `conftest.py` for available fixtures
3. See `tests/utils.py` for helper functions
4. Run `./scripts/run_tests.sh help` for options

**Happy Testing! 🎉**
