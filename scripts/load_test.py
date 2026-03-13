#!/usr/bin/env python3
"""
Load Testing Script for AgentForge API

Tests API endpoints under load to verify performance and scalability.

Dependencies:
    pip install locust

Usage:
    # Run from command line with UI
    locust -f scripts/load_test.py --host=http://localhost:8000
    
    # Run headless
    locust -f scripts/load_test.py --host=http://localhost:8000 --users 100 --spawn-rate 10 --run-time 5m --headless
    
    # Test specific scenario
    locust -f scripts/load_test.py --host=http://localhost:8000 HappenAIUser --headless
"""

import json
import random
import uuid
from locust import HttpUser, task, between, SequentialTaskSet, events
import os

# Test configuration
API_BASE_URL = os.getenv("API_URL", "http://localhost:8000")
TEST_USER_TOKEN = os.getenv("TEST_USER_TOKEN", "")  # JWT token for authenticated requests


class AuthenticatedTaskSet(SequentialTaskSet):
    """Base task set with authentication"""
    
    def on_start(self):
        """Setup - runs once per user"""
        # In production, you'd get a real token
        # For testing, use a long-lived test token
        self.token = TEST_USER_TOKEN or "test_token"
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }
        
        # Create test workspace
        response = self.client.post(
            "/api/v1/workspaces",
            json={"name": f"Load Test Workspace {uuid.uuid4().hex[:8]}"},
            headers=self.headers,
            name="/api/v1/workspaces [CREATE]"
        )
        
        if response.status_code == 201:
            self.workspace_id = response.json()["id"]
        else:
            self.workspace_id = None


class WorkspaceOperations(AuthenticatedTaskSet):
    """Test workspace operations"""
    
    @task(5)
    def list_workspaces(self):
        """List all workspaces"""
        self.client.get(
            "/api/v1/workspaces",
            headers=self.headers,
            name="/api/v1/workspaces [LIST]"
        )
    
    @task(2)
    def get_workspace(self):
        """Get workspace details"""
        if self.workspace_id:
            self.client.get(
                f"/api/v1/workspaces/{self.workspace_id}",
                headers=self.headers,
                name="/api/v1/workspaces/{id} [GET]"
            )
    
    @task(1)
    def create_folder(self):
        """Create a folder"""
        if self.workspace_id:
            self.client.post(
                f"/api/v1/workspaces/{self.workspace_id}/folders",
                json={
                    "name": f"Test Folder {random.randint(1, 1000)}",
                    "parent_id": None
                },
                headers=self.headers,
                name="/api/v1/workspaces/{id}/folders [CREATE]"
            )


class FileOperations(AuthenticatedTaskSet):
    """Test file operations"""
    
    def on_start(self):
        """Setup folders for file operations"""
        super().on_start()
        
        # Create a test folder
        if self.workspace_id:
            response = self.client.post(
                f"/api/v1/workspaces/{self.workspace_id}/folders",
                json={"name": "Load Test Files", "parent_id": None},
                headers=self.headers
            )
            if response.status_code == 201:
                self.folder_id = response.json()["id"]
            else:
                self.folder_id = None
    
    @task(3)
    def list_files(self):
        """List files in folder"""
        if self.folder_id:
            self.client.get(
                f"/api/v1/folders/{self.folder_id}/files",
                headers=self.headers,
                name="/api/v1/folders/{id}/files [LIST]"
            )
    
    @task(1)
    def upload_small_file(self):
        """Upload a small test file"""
        if self.folder_id:
            # Create a small test file
            file_content = b"Test file content " * 100  # ~1.8KB
            files = {
                "file": ("test.txt", file_content, "text/plain")
            }
            
            self.client.post(
                f"/api/v1/folders/{self.folder_id}/upload",
                files=files,
                headers={"Authorization": f"Bearer {self.token}"},  # Don't set Content-Type for multipart
                name="/api/v1/folders/{id}/upload [SMALL FILE]"
            )


class AgentOperations(AuthenticatedTaskSet):
    """Test agent operations"""
    
    @task(3)
    def list_agents(self):
        """List all agents"""
        if self.workspace_id:
            self.client.get(
                f"/api/v1/workspaces/{self.workspace_id}/agents",
                headers=self.headers,
                name="/api/v1/workspaces/{id}/agents [LIST]"
            )
    
    @task(2)
    def list_agent_templates(self):
        """List available agent templates"""
        self.client.get(
            "/api/v1/agent-templates",
            headers=self.headers,
            name="/api/v1/agent-templates [LIST]"
        )
    
    @task(1)
    def create_agent(self):
        """Create a new agent"""
        if self.workspace_id:
            self.client.post(
                f"/api/v1/workspaces/{self.workspace_id}/agents",
                json={
                    "name": f"Load Test Agent {random.randint(1, 1000)}",
                    "avatar": "🤖",
                    "system_prompt": "You are a helpful assistant.",
                    "language": "en",
                    "folder_ids": []
                },
                headers=self.headers,
                name="/api/v1/workspaces/{id}/agents [CREATE]"
            )


class ChatOperations(AuthenticatedTaskSet):
    """Test chat operations"""
    
    def on_start(self):
        """Setup agent for chat"""
        super().on_start()
        
        # Create a test agent
        if self.workspace_id:
            response = self.client.post(
                f"/api/v1/workspaces/{self.workspace_id}/agents",
                json={
                    "name": "Load Test Chat Agent",
                    "avatar": "💬",
                    "system_prompt": "You are a helpful assistant.",
                    "language": "en",
                    "folder_ids": []
                },
                headers=self.headers
            )
            if response.status_code == 201:
                self.agent_id = response.json()["id"]
            else:
                self.agent_id = None
    
    @task(5)
    def list_chat_sessions(self):
        """List chat sessions"""
        if self.agent_id:
            self.client.get(
                f"/api/v1/agents/{self.agent_id}/sessions",
                headers=self.headers,
                name="/api/v1/agents/{id}/sessions [LIST]"
            )
    
    @task(3)
    def send_chat_message(self):
        """Send a chat message"""
        if self.agent_id:
            # Create or get session
            response = self.client.post(
                f"/api/v1/agents/{self.agent_id}/sessions",
                json={"title": "Load Test Session"},
                headers=self.headers
            )
            
            if response.status_code == 201:
                session_id = response.json()["id"]
                
                # Send message
                messages = [
                    "Hello, how are you?",
                    "What is 2+2?",
                    "Tell me a joke",
                    "Explain quantum computing",
                    "What's the weather like?"
                ]
                
                self.client.post(
                    f"/api/v1/sessions/{session_id}/messages",
                    json={"content": random.choice(messages)},
                    headers=self.headers,
                    name="/api/v1/sessions/{id}/messages [CREATE]"
                )


class ReadHeavyUser(HttpUser):
    """User focused on read operations (list, get)"""
    tasks = [WorkspaceOperations, FileOperations]
    wait_time = between(1, 3)  # Wait 1-3 seconds between tasks
    weight = 3  # 60% of users


class WriteHeavyUser(HttpUser):
    """User focused on write operations (create, upload)"""
    tasks = [AgentOperations, FileOperations]
    wait_time = between(2, 5)
    weight = 1  # 20% of users


class ChatUser(HttpUser):
    """User focused on chat operations"""
    tasks = [ChatOperations]
    wait_time = between(3, 8)  # Longer wait between messages
    weight = 1  # 20% of users


class HealthCheckUser(HttpUser):
    """Lightweight user that only checks health endpoint"""
    wait_time = between(10, 30)
    
    @task
    def health_check(self):
        """Check API health"""
        self.client.get("/health", name="/health")


# ==========================================
# Custom Event Handlers
# ==========================================

@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Called when test starts"""
    print("\n" + "=" * 60)
    print("🚀 Starting AgentForge Load Test")
    print("=" * 60)
    print(f"Target: {environment.host}")
    print(f"Users: {environment.runner.target_user_count if hasattr(environment.runner, 'target_user_count') else 'N/A'}")
    print("=" * 60 + "\n")


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Called when test stops"""
    print("\n" + "=" * 60)
    print("🏁 Load Test Complete")
    print("=" * 60)
    
    # Print summary statistics
    stats = environment.stats
    print(f"\nTotal Requests: {stats.total.num_requests}")
    print(f"Total Failures: {stats.total.num_failures}")
    print(f"Average Response Time: {stats.total.avg_response_time:.2f}ms")
    print(f"Median Response Time: {stats.total.median_response_time:.2f}ms")
    print(f"95th Percentile: {stats.total.get_response_time_percentile(0.95):.2f}ms")
    print(f"99th Percentile: {stats.total.get_response_time_percentile(0.99):.2f}ms")
    print(f"Requests/sec: {stats.total.total_rps:.2f}")
    print("=" * 60 + "\n")


# ==========================================
# Standalone Test Runner
# ==========================================

def run_quick_test():
    """Run a quick test without Locust UI"""
    import httpx
    import time
    
    print("🧪 Running Quick Performance Test\n")
    
    base_url = API_BASE_URL
    headers = {"Authorization": f"Bearer {TEST_USER_TOKEN}"}
    
    # Test health endpoint
    print("Testing /health endpoint...")
    start = time.time()
    responses = []
    
    with httpx.Client() as client:
        for _ in range(100):
            try:
                r = client.get(f"{base_url}/health", timeout=10)
                responses.append(r.elapsed.total_seconds() * 1000)
            except Exception as e:
                print(f"  Error: {e}")
    
    duration = time.time() - start
    
    if responses:
        avg_time = sum(responses) / len(responses)
        max_time = max(responses)
        min_time = min(responses)
        
        print(f"\n✅ Results (100 requests):")
        print(f"  Duration: {duration:.2f}s")
        print(f"  Requests/sec: {100/duration:.2f}")
        print(f"  Avg response time: {avg_time:.2f}ms")
        print(f"  Min: {min_time:.2f}ms")
        print(f"  Max: {max_time:.2f}ms")
        
        # Check SLA
        if avg_time < 500:
            print("\n✅ Performance: EXCELLENT (avg < 500ms)")
        elif avg_time < 1000:
            print("\n⚠️  Performance: ACCEPTABLE (avg < 1s)")
        else:
            print("\n❌ Performance: POOR (avg > 1s)")
    else:
        print("\n❌ All requests failed")


if __name__ == "__main__":
    # If run directly (not via locust command), run quick test
    print("For full load test, run:")
    print("  locust -f scripts/load_test.py --host=http://localhost:8000\n")
    
    run_quick_test()
