"""
Tests for file upload/download/delete endpoints.
"""
import pytest
from httpx import AsyncClient
from uuid import uuid4
import io

from tests.utils import (
    create_test_file,
    assert_valid_uuid,
    assert_response_schema,
    create_large_file_content
)


class TestFileEndpoints:
    """Test suite for file API endpoints"""
    
    @pytest.mark.asyncio
    async def test_list_files_in_folder(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_folder, test_file
    ):
        """Should return files in folder"""
        override_auth()
        
        response = await client.get(
            f"/api/v1/folders/{test_folder.id}/files",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        # Support both list (old) and paginated response (new) formats
        files = data.get("files", data) if isinstance(data, dict) else data
        assert isinstance(files, list)
        assert len(files) >= 1
        assert any(f["id"] == str(test_file.id) for f in files)
    
    @pytest.mark.asyncio
    async def test_upload_file_success(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_folder, mock_s3
    ):
        """Should upload file successfully"""
        override_auth()
        
        file_content = b"PDF content here..."
        files = {"file": ("invoice.pdf", io.BytesIO(file_content), "application/pdf")}
        
        response = await client.post(
            f"/api/v1/folders/{test_folder.id}/files",
            files=files,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        
        assert isinstance(data, list)
        assert len(data) == 1
        
        file_data = data[0]
        assert_response_schema(file_data, ["id", "name", "size_bytes", "vector_status"])
        assert file_data["name"] == "invoice.pdf"
        assert file_data["size_bytes"] == len(file_content)
        assert file_data["vector_status"] == "pending"
        
        # Verify S3 upload was called
        mock_s3.upload_fileobj.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_upload_multiple_files(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_folder, mock_s3
    ):
        """Should upload multiple files at once"""
        override_auth()
        
        files = [
            ("files", ("file1.pdf", io.BytesIO(b"content1"), "application/pdf")),
            ("files", ("file2.pdf", io.BytesIO(b"content2"), "application/pdf")),
        ]
        
        response = await client.post(
            f"/api/v1/folders/{test_folder.id}/files",
            files=files,
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.json()
        assert len(data) == 2
    
    @pytest.mark.asyncio
    async def test_upload_file_exceeds_size_limit(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_folder
    ):
        """Should reject files exceeding size limit"""
        override_auth()
        
        # Create 15MB file (assuming limit is 10MB for starter plan)
        large_content = create_large_file_content(15)
        files = {"file": ("large.pdf", io.BytesIO(large_content), "application/pdf")}
        
        response = await client.post(
            f"/api/v1/folders/{test_folder.id}/files",
            files=files,
            headers=auth_headers
        )
        
        assert response.status_code in [413, 400]
    
    @pytest.mark.asyncio
    async def test_upload_disallowed_file_type(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_folder
    ):
        """Should reject disallowed file types"""
        override_auth()
        
        files = {"file": ("virus.exe", io.BytesIO(b"malware"), "application/x-msdownload")}
        
        response = await client.post(
            f"/api/v1/folders/{test_folder.id}/files",
            files=files,
            headers=auth_headers
        )
        
        assert response.status_code == 400
    
    @pytest.mark.asyncio
    async def test_get_file_details(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_file
    ):
        """Should return file details"""
        override_auth()
        
        response = await client.get(f"/api/v1/files/{test_file.id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        
        assert data["id"] == str(test_file.id)
        assert data["name"] == test_file.name
        assert data["vector_status"] == test_file.vector_status.value
    
    @pytest.mark.asyncio
    async def test_download_file_returns_presigned_url(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_file, mock_s3
    ):
        """Should generate presigned URL for download"""
        override_auth()
        
        mock_s3.generate_presigned_url.return_value = "https://s3.amazonaws.com/presigned-url"
        
        response = await client.get(
            f"/api/v1/files/{test_file.id}/download",
            headers=auth_headers,
            follow_redirects=False
        )
        
        # Should redirect to presigned URL
        assert response.status_code in [200, 307, 302]
        
        if response.status_code == 307:
            assert "location" in response.headers
            assert "presigned" in response.headers["location"]
        
        # Verify presigned URL was generated
        mock_s3.generate_presigned_url.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_delete_file_success(
        self, client: AsyncClient, auth_headers, override_auth, test_user, test_file, mock_s3, mock_qdrant
    ):
        """Should delete file from S3, Qdrant, and DB"""
        override_auth()
        
        response = await client.delete(f"/api/v1/files/{test_file.id}", headers=auth_headers)
        
        assert response.status_code == 204
        
        # Verify S3 deletion
        mock_s3.delete_object.assert_called_once()
        
        # Verify Qdrant deletion
        mock_qdrant.delete.assert_called_once()
        
        # Verify DB deletion
        get_response = await client.get(f"/api/v1/files/{test_file.id}", headers=auth_headers)
        assert get_response.status_code == 404
    
    @pytest.mark.asyncio
    async def test_get_file_unauthorized(
        self, client: AsyncClient, auth_headers, override_auth, test_user, other_user_workspace, db_session
    ):
        """Should return 403 when accessing other user's file"""
        override_auth()
        
        from app.models.folder import Folder
        from app.models.file import File
        
        other_folder = Folder(
            id=uuid4(),
            workspace_id=other_user_workspace.id,
            name="Other Folder"
        )
        db_session.add(other_folder)
        db_session.flush()
        
        other_file = File(
            id=uuid4(),
            folder_id=other_folder.id,
            name="other.pdf",
            s3_key="other/file.pdf",
            file_type="pdf",
            size_bytes=1000
        )
        db_session.add(other_file)
        db_session.commit()
        
        response = await client.get(f"/api/v1/files/{other_file.id}", headers=auth_headers)
        assert response.status_code == 403
    
    @pytest.mark.asyncio
    async def test_check_vectorization_status(
        self, client: AsyncClient, auth_headers, override_auth, test_user, pending_file
    ):
        """Should return vectorization status"""
        override_auth()
        
        response = await client.get(f"/api/v1/files/{pending_file.id}", headers=auth_headers)
        
        assert response.status_code == 200
        data = response.json()
        assert data["vector_status"] == "pending"
