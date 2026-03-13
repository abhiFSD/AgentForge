# AgentForge Backend

FastAPI backend for AgentForge with file upload, vectorization, and RAG capabilities.

## Features

- ✅ **File Upload & Management**
  - Presigned S3 URLs for direct browser upload
  - Support for PDF, TXT, MD, CSV files
  - File metadata tracking
  
- ✅ **Vectorization Pipeline**
  - Automatic text extraction from uploaded files
  - Chunking with overlap for better context
  - AWS Bedrock Titan embeddings
  - Qdrant vector storage
  - Background processing with Celery
  
- ✅ **RAG (Retrieval-Augmented Generation)**
  - Vector similarity search
  - Folder-based access control
  - Configurable top-k and score threshold
  
- ✅ **Authentication & Authorization**
  - Clerk integration
  - JWT token verification
  - User-based resource isolation

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Browser   │────▶│   FastAPI    │────▶│  PostgreSQL │
│  (Upload)   │     │   Backend    │     │  (Metadata) │
└─────────────┘     └──────────────┘     └─────────────┘
       │                    │                     
       │                    ▼                     
       │            ┌──────────────┐             
       │            │    Celery    │             
       │            │   Worker     │             
       │            └──────────────┘             
       │                    │                     
       ▼                    ▼                     
┌─────────────┐     ┌──────────────┐             
│   AWS S3    │     │   Qdrant     │             
│  (Storage)  │     │  (Vectors)   │             
└─────────────┘     └──────────────┘             
                            ▲                     
                            │                     
                    ┌──────────────┐             
                    │ AWS Bedrock  │             
                    │ (Embeddings) │             
                    └──────────────┘             
```

## Installation

### 1. Install Dependencies

```bash
cd projects/agentforge/backend
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your credentials
```

### 3. Setup Database

```bash
# Run migrations
alembic upgrade head

# Seed initial data (optional)
python scripts/seed_data.py
```

### 4. Start Services

#### Option A: Development (All-in-one)

```bash
# Start API server
uvicorn app.main:app --reload --port 8000

# In another terminal, start Celery worker
celery -A app.workers.file_vectorization:celery_app worker --loglevel=info

# In another terminal, start Redis (if not running)
redis-server
```

#### Option B: Production (Docker)

```bash
docker-compose up -d
```

## API Endpoints

### File Upload Flow

#### 1. Request Upload URL

```http
POST /api/v1/folders/{folder_id}/files/upload-url
Content-Type: application/json

{
  "filename": "invoice.pdf",
  "file_type": "application/pdf",
  "file_size": 245678,
  "folder_id": "770e8400-e29b-41d4-a716-446655440000"
}
```

Response:
```json
{
  "file_id": "880e8400-e29b-41d4-a716-446655440000",
  "upload_url": "https://s3.amazonaws.com/...",
  "upload_fields": {
    "key": "users/550e8400/files/880e8400-invoice.pdf",
    "AWSAccessKeyId": "...",
    "policy": "...",
    "signature": "..."
  },
  "s3_key": "users/550e8400/files/880e8400-invoice.pdf",
  "expires_in": 3600
}
```

#### 2. Upload to S3 (Browser)

```javascript
const formData = new FormData();
Object.entries(uploadFields).forEach(([key, value]) => {
  formData.append(key, value);
});
formData.append('file', fileBlob);

await fetch(uploadUrl, {
  method: 'POST',
  body: formData
});
```

#### 3. Confirm Upload

```http
POST /api/v1/folders/{folder_id}/files/confirm
Content-Type: application/json

{
  "file_id": "880e8400-e29b-41d4-a716-446655440000"
}
```

Response:
```json
{
  "id": "880e8400-e29b-41d4-a716-446655440000",
  "folder_id": "770e8400-e29b-41d4-a716-446655440000",
  "name": "invoice.pdf",
  "s3_key": "users/550e8400/files/880e8400-invoice.pdf",
  "file_type": "pdf",
  "size_bytes": 245678,
  "vector_status": "processing",
  "created_at": "2026-02-12T10:00:00Z",
  "updated_at": "2026-02-12T10:00:00Z"
}
```

### Other Endpoints

- `GET /api/v1/folders/{folder_id}/files` - List files
- `GET /api/v1/files/{file_id}` - Get file details
- `GET /api/v1/files/{file_id}/download` - Get download URL
- `DELETE /api/v1/files/{file_id}` - Delete file
- `GET /api/v1/files/{file_id}/vector-status` - Check vectorization status

## Vectorization Pipeline

### How It Works

1. **Upload Confirmation** triggers Celery task
2. **File Download** from S3 to memory
3. **Text Extraction** using type-specific parsers:
   - PDF: PyPDF2 with page markers
   - TXT/MD: chardet for encoding detection
   - CSV: Pandas (TODO)
4. **Chunking** into ~500 token segments with 50 token overlap
5. **Embedding** using AWS Bedrock Titan (1024 dimensions)
6. **Storage** in Qdrant with metadata:
   - `file_id`, `user_id`, `folder_id`
   - `chunk_index`, `content`
   - `start_char`, `end_char`
7. **Status Update** to `ready` or `error`

### Monitoring

Check vectorization status:

```http
GET /api/v1/files/{file_id}/vector-status
```

Response:
```json
{
  "file_id": "880e8400-e29b-41d4-a716-446655440000",
  "status": "ready",
  "error": null
}
```

## RAG Service

### Search Vectors

```python
from app.services.rag_service import RAGService

rag_service = RAGService(db)

results = await rag_service.search_vectors(
    user_id=user_id,
    query="What are the total expenses?",
    folder_ids=[folder_id],
    top_k=5,
    score_threshold=0.7
)

# Results format:
# [
#   {
#     'content': 'Relevant text chunk...',
#     'file_id': '...',
#     'score': 0.92,
#     'metadata': {...}
#   },
#   ...
# ]
```

### Delete Vectors

```python
# Delete single file
rag_service.delete_file_vectors(file_id, user_id)

# Delete entire folder
rag_service.delete_folder_vectors(folder_id, user_id)
```

## Configuration

### File Size Limits

Configurable per plan in `file_service.py`:

```python
# Free plan
max_size = 100 * 1024 * 1024  # 100MB

# Paid plans
max_size = 500 * 1024 * 1024  # 500MB
```

### Supported File Types

- `pdf` - PDF documents
- `txt` - Plain text
- `md`, `markdown` - Markdown files
- `csv` - CSV files (basic support)

To add more types, extend `app/utils/parsers.py`.

### Chunking Parameters

In `RAGService`:

```python
CHUNK_SIZE = 500  # tokens (approximate)
CHUNK_OVERLAP = 50  # overlap tokens
```

Adjust based on:
- Document structure
- Query patterns
- Model context limits

## Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=app tests/

# Specific test file
pytest tests/services/test_file_service.py -v
```

## Deployment

### Environment Variables

Required:
- `DATABASE_URL` - PostgreSQL connection string
- `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` - AWS credentials
- `S3_BUCKET_NAME` - S3 bucket for file storage
- `QDRANT_URL`, `QDRANT_API_KEY` - Qdrant connection
- `CLERK_SECRET_KEY` - Clerk authentication
- `CELERY_BROKER_URL` - Redis URL for Celery

### Scaling

- **API**: Scale horizontally with load balancer
- **Workers**: Scale Celery workers based on queue depth
- **Database**: Use connection pooling (pgBouncer)
- **Redis**: Use managed Redis (AWS ElastiCache)

## Troubleshooting

### Vectorization Stuck in "Processing"

```bash
# Check Celery logs
celery -A app.workers.file_vectorization inspect active

# Retry failed task
celery -A app.workers.file_vectorization call vectorize_file --args='["file_id", "user_id"]'
```

### S3 Upload Fails

- Check CORS configuration on S3 bucket
- Verify presigned URL hasn't expired (1 hour default)
- Check file size against limits

### Qdrant Connection Issues

- Verify `QDRANT_URL` and `QDRANT_API_KEY`
- Check network connectivity
- Ensure collection exists (auto-created on first use)

## Next Steps

- [ ] Implement CSV parsing with pandas
- [ ] Add support for DOCX, XLSX files
- [ ] Implement OCR for scanned PDFs
- [ ] Add file preview generation
- [ ] Implement vector search caching
- [ ] Add batch upload support

## License

Proprietary - AgentForge

## Support

For issues, contact: dev@example.com
