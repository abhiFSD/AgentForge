"""
Test utility functions for AgentForge backend tests.
"""
import io
import json
from typing import Dict, Any, List
from uuid import UUID
from datetime import datetime


def create_test_file(filename: str = "test.pdf", content: bytes = b"PDF content", content_type: str = "application/pdf"):
    """Create a test file object for upload"""
    return (filename, io.BytesIO(content), content_type)


def create_mock_sse_stream(chunks: List[Dict[str, Any]]):
    """Create a mock Server-Sent Events stream"""
    for chunk in chunks:
        yield f"data: {json.dumps(chunk)}\n\n"


def parse_sse_response(response_text: str) -> List[Dict[str, Any]]:
    """Parse SSE response into list of data chunks"""
    chunks = []
    for line in response_text.split('\n'):
        if line.startswith('data: '):
            data = json.loads(line[6:])
            chunks.append(data)
    return chunks


def assert_valid_uuid(value: str) -> bool:
    """Assert that a string is a valid UUID"""
    try:
        UUID(value)
        return True
    except (ValueError, TypeError):
        return False


def assert_valid_datetime(value: str) -> bool:
    """Assert that a string is a valid ISO datetime"""
    try:
        datetime.fromisoformat(value.replace('Z', '+00:00'))
        return True
    except (ValueError, TypeError):
        return False


def create_mock_qdrant_search_result(file_id: str, content: str, score: float = 0.95):
    """Create a mock Qdrant search result"""
    class MockResult:
        def __init__(self):
            self.id = str(UUID)
            self.score = score
            self.payload = {
                'file_id': file_id,
                'content': content,
                'chunk_index': 0,
                'user_id': 'test-user-id',
                'folder_id': 'test-folder-id'
            }
    return MockResult()


def create_mock_bedrock_stream(text: str):
    """Create a mock Bedrock streaming response"""
    words = text.split()
    chunks = []
    for word in words:
        chunks.append({"type": "content", "data": word + " "})
    chunks.append({"type": "done", "data": {}})
    return chunks


def assert_error_response(response_data: Dict[str, Any], status_code: int, error_message: str = None):
    """Assert that response is an error with expected format"""
    assert "error" in response_data or "detail" in response_data
    if error_message:
        error = response_data.get("error", {}).get("message") or response_data.get("detail")
        assert error_message.lower() in str(error).lower()


def create_test_workspace_hierarchy(db_session, user):
    """Create a complete workspace hierarchy for testing"""
    from app.models.workspace import Workspace
    from app.models.folder import Folder
    from app.models.file import File, VectorStatus
    from uuid import uuid4
    
    workspace = Workspace(
        id=uuid4(),
        user_id=user.id,
        name="Test Hierarchy"
    )
    db_session.add(workspace)
    db_session.flush()
    
    folder1 = Folder(
        id=uuid4(),
        workspace_id=workspace.id,
        name="Folder 1",
        parent_id=None
    )
    folder2 = Folder(
        id=uuid4(),
        workspace_id=workspace.id,
        name="Folder 2",
        parent_id=None
    )
    db_session.add_all([folder1, folder2])
    db_session.flush()
    
    file1 = File(
        id=uuid4(),
        folder_id=folder1.id,
        name="file1.pdf",
        s3_key="test/file1.pdf",
        file_type="pdf",
        size_bytes=1000,
        vector_status=VectorStatus.READY
    )
    file2 = File(
        id=uuid4(),
        folder_id=folder2.id,
        name="file2.pdf",
        s3_key="test/file2.pdf",
        file_type="pdf",
        size_bytes=2000,
        vector_status=VectorStatus.READY
    )
    db_session.add_all([file1, file2])
    db_session.commit()
    
    return {
        "workspace": workspace,
        "folders": [folder1, folder2],
        "files": [file1, file2]
    }


def assert_response_schema(data: Dict[str, Any], required_fields: List[str]):
    """Assert that response data contains required fields"""
    for field in required_fields:
        assert field in data, f"Missing required field: {field}"


def create_large_file_content(size_mb: int) -> bytes:
    """Create large file content for testing file size limits"""
    return b"X" * (size_mb * 1024 * 1024)


class MockAsyncGenerator:
    """Mock async generator for testing streaming"""
    def __init__(self, items):
        self.items = items
        self.index = 0
    
    def __aiter__(self):
        return self
    
    async def __anext__(self):
        if self.index >= len(self.items):
            raise StopAsyncIteration
        item = self.items[self.index]
        self.index += 1
        return item
