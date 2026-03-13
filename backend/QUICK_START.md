# Quick Start - Workspace & Folder APIs

## Prerequisites

1. **Database Setup**
   ```bash
   # Ensure PostgreSQL is running
   # Run migrations to create tables
   alembic upgrade head
   ```

2. **Environment Variables**
   ```bash
   # Copy .env.example to .env and fill in:
   CLERK_SECRET_KEY=your_clerk_secret
   CLERK_PUBLISHABLE_KEY=your_clerk_publishable
   CLERK_DOMAIN=clerk.agentforge.com
   CLERK_FRONTEND_API=your_clerk_frontend_api
   DATABASE_URL=postgresql://user:pass@localhost/agentforge
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Server

```bash
# From backend directory
uvicorn app.main:app --reload --port 8000
```

Server will start at: `http://localhost:8000`

API docs available at: `http://localhost:8000/docs`

## Testing with cURL

### 1. Get JWT Token
First, authenticate via Clerk to get a JWT token:
```bash
# This would typically come from your frontend
TOKEN="your_jwt_token_here"
```

### 2. Create Workspace
```bash
curl -X POST http://localhost:8000/api/workspaces \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "My Workspace"}'

# Response: {"id": "...", "name": "My Workspace", ...}
```

### 3. List Workspaces
```bash
curl http://localhost:8000/api/workspaces \
  -H "Authorization: Bearer $TOKEN"
```

### 4. Create Folder
```bash
WORKSPACE_ID="your_workspace_id"

curl -X POST http://localhost:8000/api/workspaces/$WORKSPACE_ID/folders \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Invoices", "parent_id": null}'
```

### 5. Create Nested Folder
```bash
PARENT_ID="parent_folder_id"

curl -X POST http://localhost:8000/api/workspaces/$WORKSPACE_ID/folders \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "2026", "parent_id": "'$PARENT_ID'"}'
```

### 6. List Folders
```bash
curl http://localhost:8000/api/workspaces/$WORKSPACE_ID/folders \
  -H "Authorization: Bearer $TOKEN"
```

### 7. Get Folder Tree
```bash
FOLDER_ID="your_folder_id"

curl http://localhost:8000/api/folders/$FOLDER_ID/tree \
  -H "Authorization: Bearer $TOKEN"
```

### 8. Get Workspace Stats
```bash
curl http://localhost:8000/api/workspaces/$WORKSPACE_ID/stats \
  -H "Authorization: Bearer $TOKEN"
```

### 9. Update Folder
```bash
curl -X PATCH http://localhost:8000/api/folders/$FOLDER_ID \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Renamed Folder"}'
```

### 10. Delete Folder
```bash
curl -X DELETE http://localhost:8000/api/folders/$FOLDER_ID \
  -H "Authorization: Bearer $TOKEN"
```

## Running Tests

```bash
# Install test dependencies
pip install -r requirements-dev.txt

# Run all tests
pytest

# Run workspace tests only
pytest tests/api/test_workspaces.py

# Run folder tests only
pytest tests/api/test_folders.py

# Run with coverage
pytest --cov=app tests/

# Run with verbose output
pytest -v tests/
```

## Testing with Swagger UI

1. Open browser to: `http://localhost:8000/docs`
2. Click "Authorize" button
3. Enter your JWT token: `Bearer <token>`
4. Try out the endpoints directly in the browser

## Common Issues

### 1. Authentication Errors
```
401 Unauthorized: Could not validate credentials
```
**Solution:** Ensure your JWT token is valid and not expired

### 2. Workspace Not Found
```
404 Not Found: Workspace not found
```
**Solution:** Verify the workspace ID and that it belongs to your user

### 3. Circular Reference Error
```
400 Bad Request: Cannot move folder into its own descendant
```
**Solution:** This is expected behavior preventing infinite loops

### 4. Database Connection Error
```
Could not connect to database
```
**Solution:** Check DATABASE_URL and ensure PostgreSQL is running

## Development Workflow

1. **Make Changes**
   - Edit code in `app/` directory
   - Server auto-reloads with `--reload` flag

2. **Test Changes**
   ```bash
   pytest tests/
   ```

3. **Check Code Quality**
   ```bash
   # Format code
   black app/
   
   # Check types
   mypy app/
   
   # Lint
   flake8 app/
   ```

4. **Update Database**
   ```bash
   # Create migration
   alembic revision --autogenerate -m "Description"
   
   # Apply migration
   alembic upgrade head
   ```

## Next Steps

After verifying these APIs work:

1. **Implement File APIs** (TASK-022 to TASK-029)
   - File upload/download
   - S3 integration
   - File management

2. **Add Background Jobs**
   - Celery/SQS setup
   - S3 cleanup tasks
   - Qdrant vector deletion

3. **Add Rate Limiting**
   - Enforce plan limits
   - Storage quotas
   - Request throttling

## Documentation

- **API Docs:** See `WORKSPACE_FOLDER_API.md`
- **Completion Summary:** See `COMPLETION_SUMMARY.md`
- **Backend Spec:** See `BACKEND_SPEC.md`

## Support

For issues or questions:
1. Check the documentation
2. Review test cases for usage examples
3. Check Swagger UI for endpoint details

---

**Happy Coding!** 🚀
