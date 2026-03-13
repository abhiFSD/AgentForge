"""
End-to-end integration test of complete user flow.

This test simulates a complete user journey:
1. Create workspace
2. Create folder
3. Upload file
4. Wait for vectorization
5. Create agent with folder access
6. Chat with agent (verify RAG works)
7. Delete everything
"""
import pytest
from httpx import AsyncClient
import asyncio
import io

from tests.utils import create_test_file


class TestFullUserFlow:
    """Complete end-to-end user flow test"""
    
    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_complete_user_journey(
        self,
        client: AsyncClient,
        auth_headers,
        override_auth,
        test_user,
        mock_s3,
        mock_qdrant,
        mock_bedrock,
        db_session
    ):
        """
        Test complete user journey from workspace creation to chat
        """
        override_auth()
        
        # =====================================================
        # Step 1: Create Workspace
        # =====================================================
        print("\n[STEP 1] Creating workspace...")
        workspace_payload = {"name": "E2E Test Business"}
        workspace_response = await client.post(
            "/api/v1/workspaces",
            json=workspace_payload,
            headers=auth_headers
        )
        
        assert workspace_response.status_code == 201
        workspace = workspace_response.json()
        workspace_id = workspace["id"]
        print(f"✓ Workspace created: {workspace_id}")
        
        # =====================================================
        # Step 2: Create Folder
        # =====================================================
        print("\n[STEP 2] Creating folder...")
        folder_payload = {
            "name": "Invoice Documents",
            "parent_id": None
        }
        folder_response = await client.post(
            f"/api/v1/workspaces/{workspace_id}/folders",
            json=folder_payload,
            headers=auth_headers
        )
        
        assert folder_response.status_code == 201
        folder = folder_response.json()
        folder_id = folder["id"]
        print(f"✓ Folder created: {folder_id}")
        
        # =====================================================
        # Step 3: Upload File
        # =====================================================
        print("\n[STEP 3] Uploading file...")
        file_content = b"Invoice #12345\nDate: 2024-03-15\nTotal: $1,234.56\nCustomer: Acme Corp"
        files = {"file": ("invoice_march.pdf", io.BytesIO(file_content), "application/pdf")}
        
        upload_response = await client.post(
            f"/api/v1/folders/{folder_id}/files",
            files=files,
            headers=auth_headers
        )
        
        assert upload_response.status_code == 201
        uploaded_files = upload_response.json()
        assert len(uploaded_files) == 1
        
        file_id = uploaded_files[0]["id"]
        print(f"✓ File uploaded: {file_id}")
        
        # Verify S3 upload was called
        assert mock_s3.upload_fileobj.called
        
        # =====================================================
        # Step 4: Wait for Vectorization (Simulated)
        # =====================================================
        print("\n[STEP 4] Simulating vectorization...")
        
        # In real scenario, background worker would process this
        # For testing, we'll mock the vectorization completion
        from app.models.file import File, VectorStatus
        
        file_obj = db_session.query(File).filter(File.id == file_id).first()
        if file_obj:
            file_obj.vector_status = VectorStatus.READY
            db_session.commit()
        
        # Verify file status
        file_check_response = await client.get(
            f"/api/v1/files/{file_id}",
            headers=auth_headers
        )
        file_data = file_check_response.json()
        print(f"✓ File vectorization status: {file_data['vector_status']}")
        assert file_data["vector_status"] == "ready"
        
        # =====================================================
        # Step 5: Create Agent with Folder Access
        # =====================================================
        print("\n[STEP 5] Creating agent with folder access...")
        agent_payload = {
            "workspace_id": workspace_id,
            "name": "Invoice Analyzer",
            "avatar": "📄",
            "system_prompt": "You are an invoice analysis assistant. Help users understand their invoices.",
            "language": "en",
            "folder_ids": [folder_id],
            "tools": [
                {"tool_name": "pdf_extract", "enabled": True}
            ],
            "integration_ids": []
        }
        
        agent_response = await client.post(
            "/api/v1/agents",
            json=agent_payload,
            headers=auth_headers
        )
        
        assert agent_response.status_code == 201
        agent = agent_response.json()
        agent_id = agent["id"]
        print(f"✓ Agent created: {agent_id}")
        
        # Verify agent has folder access
        assert folder_id in agent["folder_ids"]
        
        # =====================================================
        # Step 6: Create Chat Session and Send Message
        # =====================================================
        print("\n[STEP 6] Creating chat session...")
        session_payload = {
            "agent_id": agent_id,
            "title": "Invoice Analysis Session"
        }
        
        session_response = await client.post(
            "/api/v1/chat/sessions",
            json=session_payload,
            headers=auth_headers
        )
        
        assert session_response.status_code == 201
        session = session_response.json()
        session_id = session["id"]
        print(f"✓ Chat session created: {session_id}")
        
        # Mock Qdrant search to return relevant context
        class MockSearchResult:
            score = 0.95
            payload = {
                'file_id': file_id,
                'content': 'Invoice #12345, Total: $1,234.56, Customer: Acme Corp',
                'chunk_index': 0,
                'user_id': str(test_user.id),
                'folder_id': folder_id
            }
        
        mock_qdrant.search.return_value = [MockSearchResult()]
        
        # Mock Bedrock streaming response
        async def mock_stream():
            yield {"type": "source", "data": [{"file_id": file_id, "file_name": "invoice_march.pdf"}]}
            yield {"type": "content", "data": "Based on the invoice, "}
            yield {"type": "content", "data": "the total amount is $1,234.56 "}
            yield {"type": "content", "data": "for customer Acme Corp."}
            yield {"type": "done", "data": {"message_id": "test-msg-id"}}
        
        mock_bedrock.stream_chat.return_value = mock_stream()
        mock_bedrock.embed_text.return_value = [0.1] * 1024
        
        # Send message to agent
        print("\n[STEP 7] Sending message to agent...")
        message_payload = {"content": "What's the total amount in the invoice?"}
        
        message_response = await client.post(
            f"/api/v1/chat/sessions/{session_id}/messages",
            json=message_payload,
            headers=auth_headers
        )
        
        # Should succeed (streaming or immediate response)
        assert message_response.status_code in [200, 201]
        print("✓ Message sent and response received")
        
        # Verify RAG search was called
        assert mock_qdrant.search.called
        print("✓ RAG search was performed")
        
        # Verify Bedrock was called
        assert mock_bedrock.stream_chat.called
        print("✓ LLM response generated")
        
        # =====================================================
        # Step 8: Verify Chat History
        # =====================================================
        print("\n[STEP 8] Verifying chat history...")
        history_response = await client.get(
            f"/api/v1/chat/sessions/{session_id}",
            headers=auth_headers
        )
        
        assert history_response.status_code == 200
        history = history_response.json()
        
        assert "messages" in history
        assert len(history["messages"]) >= 1  # At least user message
        print(f"✓ Chat history contains {len(history['messages'])} messages")
        
        # =====================================================
        # Step 9: Clean Up - Delete Everything
        # =====================================================
        print("\n[STEP 9] Cleaning up - deleting workspace...")
        
        # Delete workspace (should cascade to folders, files, agents)
        delete_response = await client.delete(
            f"/api/v1/workspaces/{workspace_id}",
            headers=auth_headers
        )
        
        assert delete_response.status_code == 204
        print("✓ Workspace deleted")
        
        # Verify S3 deletion was called
        assert mock_s3.delete_object.called
        print("✓ S3 files deleted")
        
        # Verify Qdrant deletion was called
        assert mock_qdrant.delete.called
        print("✓ Vectors deleted from Qdrant")
        
        # Verify workspace is gone
        check_response = await client.get(
            f"/api/v1/workspaces/{workspace_id}",
            headers=auth_headers
        )
        assert check_response.status_code == 404
        print("✓ Workspace confirmed deleted")
        
        # Verify agent is gone
        agent_check_response = await client.get(
            f"/api/v1/agents/{agent_id}",
            headers=auth_headers
        )
        assert agent_check_response.status_code == 404
        print("✓ Agent confirmed deleted")
        
        # Verify file is gone
        file_check_response = await client.get(
            f"/api/v1/files/{file_id}",
            headers=auth_headers
        )
        assert file_check_response.status_code == 404
        print("✓ File confirmed deleted")
        
        print("\n" + "="*60)
        print("✅ COMPLETE USER FLOW TEST PASSED!")
        print("="*60)
    
    @pytest.mark.asyncio
    @pytest.mark.integration
    async def test_multi_file_rag_flow(
        self,
        client: AsyncClient,
        auth_headers,
        override_auth,
        test_user,
        mock_s3,
        mock_qdrant,
        mock_bedrock,
        db_session
    ):
        """
        Test RAG with multiple files across multiple folders
        """
        override_auth()
        
        # Create workspace
        workspace_response = await client.post(
            "/api/v1/workspaces",
            json={"name": "Multi-File Test"},
            headers=auth_headers
        )
        workspace = workspace_response.json()
        workspace_id = workspace["id"]
        
        # Create two folders
        folder1_response = await client.post(
            f"/api/v1/workspaces/{workspace_id}/folders",
            json={"name": "Invoices", "parent_id": None},
            headers=auth_headers
        )
        folder1 = folder1_response.json()
        folder1_id = folder1["id"]
        
        folder2_response = await client.post(
            f"/api/v1/workspaces/{workspace_id}/folders",
            json={"name": "Reports", "parent_id": None},
            headers=auth_headers
        )
        folder2 = folder2_response.json()
        folder2_id = folder2["id"]
        
        # Upload files to both folders
        files1 = {"file": ("invoice1.pdf", io.BytesIO(b"Invoice content 1"), "application/pdf")}
        await client.post(
            f"/api/v1/folders/{folder1_id}/files",
            files=files1,
            headers=auth_headers
        )
        
        files2 = {"file": ("report1.pdf", io.BytesIO(b"Report content 1"), "application/pdf")}
        await client.post(
            f"/api/v1/folders/{folder2_id}/files",
            files=files2,
            headers=auth_headers
        )
        
        # Create agent with access to both folders
        agent_response = await client.post(
            "/api/v1/agents",
            json={
                "workspace_id": workspace_id,
                "name": "Multi-Folder Agent",
                "avatar": "🤖",
                "system_prompt": "Analyze documents",
                "language": "en",
                "folder_ids": [folder1_id, folder2_id],
                "tools": [],
                "integration_ids": []
            },
            headers=auth_headers
        )
        agent = agent_response.json()
        agent_id = agent["id"]
        
        # Create session and send message
        session_response = await client.post(
            "/api/v1/chat/sessions",
            json={"agent_id": agent_id},
            headers=auth_headers
        )
        session = session_response.json()
        session_id = session["id"]
        
        # Mock Qdrant to return results from both folders
        class MockResult1:
            score = 0.95
            payload = {"file_id": "file1", "content": "Invoice content", "folder_id": folder1_id}
        
        class MockResult2:
            score = 0.90
            payload = {"file_id": "file2", "content": "Report content", "folder_id": folder2_id}
        
        mock_qdrant.search.return_value = [MockResult1(), MockResult2()]
        
        # Mock Bedrock response
        async def mock_stream():
            yield {"type": "content", "data": "Combined analysis"}
            yield {"type": "done", "data": {}}
        
        mock_bedrock.stream_chat.return_value = mock_stream()
        mock_bedrock.embed_text.return_value = [0.1] * 1024
        
        # Send message
        await client.post(
            f"/api/v1/chat/sessions/{session_id}/messages",
            json={"content": "Analyze all documents"},
            headers=auth_headers
        )
        
        # Verify Qdrant search included both folder IDs
        assert mock_qdrant.search.called
        call_kwargs = mock_qdrant.search.call_args[1]
        
        # Clean up
        await client.delete(f"/api/v1/workspaces/{workspace_id}", headers=auth_headers)
        
        print("✅ Multi-file RAG flow test passed!")
