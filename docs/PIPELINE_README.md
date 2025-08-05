# PDF Loading and Indexing Pipeline

This document explains how to use the PDF loading and indexing pipeline in your RAG system.

## 🚀 Quick Start

### 1. Start the Services

```bash
# Start all services (Weaviate, Ollama, etc.)
docker-compose up -d

# Check if services are running
docker-compose ps
```

### 2. Upload and Process a PDF

#### Option A: Using the Web Interface
1. Open http://localhost:8000 in your browser
2. Drag and drop a PDF file onto the upload area
3. The file will be automatically processed and indexed

#### Option B: Using the API
```bash
# Upload a PDF file
curl -X POST "http://localhost:8000/api/documents/upload" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@your_document.pdf"

# Check processing status
curl "http://localhost:8000/api/pipeline/status/{document_id}"

# List all processing jobs
curl "http://localhost:8000/api/pipeline/status"
```

#### Option C: Using the Test Script
```bash
# First, place a PDF file in the uploads directory
cp your_document.pdf data/uploads/test-doc-001_sample.pdf

# Run the test script
python test_pipeline.py
```

## 🔧 Pipeline Components

### 1. Document Loader (`backend/core/data_processing_pipeline/loader.py`)
- **Purpose**: Loads documents from various formats (PDF, DOCX, TXT, MD)
- **Features**: 
  - Uses LlamaIndex readers for robust document parsing
  - Handles different file formats automatically
  - Extracts text and metadata

### 2. Document Processor (`backend/core/data_processing_pipeline/processor.py`)
- **Purpose**: Chunks documents into smaller pieces for better retrieval
- **Features**:
  - Sentence-based chunking with configurable size and overlap
  - Preserves document metadata
  - Optimized for vector search

### 3. Document Indexer (`backend/core/data_processing_pipeline/simple_embeddings_indexer.py`)
- **Purpose**: Stores processed documents in Weaviate vector database
- **Features**:
  - Uses HuggingFace embeddings (sentence-transformers)
  - Creates searchable vector collections
  - Handles Weaviate authentication and configuration

### 4. Pipeline Orchestrator (`backend/core/data_processing_pipeline/orchestrator.py`)
- **Purpose**: Coordinates the entire processing workflow
- **Features**:
  - Manages processing jobs and status tracking
  - Provides progress updates
  - Handles errors and recovery

## 📊 Processing Flow

```
1. Upload PDF → 2. Load Document → 3. Process & Chunk → 4. Index in Vector DB
     ↓              ↓                    ↓                    ↓
   File saved    LlamaIndex          SentenceSplitter     Weaviate + Embeddings
   to disk       Document objects    Chunks              Vector collection
```

## 🔍 Monitoring and Status

### Processing Status Types
- `PENDING`: Document uploaded, waiting to be processed
- `PROCESSING`: Currently being processed
- `COMPLETED`: Successfully processed and indexed
- `FAILED`: Processing failed with error
- `CANCELLED`: Processing was cancelled

### Progress Tracking
The pipeline provides real-time progress updates:
- 0-20%: Document loading
- 20-60%: Processing and chunking
- 60-90%: Vector indexing
- 90-100%: Finalization

## 🛠️ Configuration

### Environment Variables
```bash
# Weaviate Configuration
WEAVIATE_URL=http://localhost:8080
WEAVIATE_API_KEY=your_api_key  # Optional

# Processing Configuration
UPLOAD_DIR=./data/uploads
CHUNK_SIZE=1024
CHUNK_OVERLAP=200

# Embedding Configuration
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

### Customizing Chunking
You can adjust the chunking parameters in `backend/core/data_processing_pipeline/processor.py`:
```python
processor = DocumentProcessor(
    chunk_size=1024,      # Size of each chunk
    chunk_overlap=200     # Overlap between chunks
)
```

## 🐛 Troubleshooting

### Common Issues

1. **Weaviate Connection Failed**
   ```bash
   # Check if Weaviate is running
   docker-compose ps weaviate
   
   # Check Weaviate logs
   docker-compose logs weaviate
   ```

2. **PDF Loading Issues**
   - Ensure the PDF is not password-protected
   - Check if the file is corrupted
   - Verify file size is under 10MB limit

3. **Processing Stuck**
   ```bash
   # Check processing status
   curl "http://localhost:8000/api/pipeline/status"
   
   # Cancel stuck jobs
   curl -X DELETE "http://localhost:8000/api/pipeline/cancel/{document_id}"
   ```

4. **Memory Issues**
   - Increase Docker memory allocation
   - Reduce chunk size in processor configuration
   - Process smaller documents

### Debug Mode
Enable debug logging by setting:
```bash
DEBUG=True
LOG_LEVEL=DEBUG
```

## 📈 Performance Tips

1. **Optimal Chunk Size**: 512-1024 characters for most documents
2. **Batch Processing**: Process multiple documents sequentially
3. **Memory Management**: Monitor memory usage during large document processing
4. **Vector Database**: Ensure Weaviate has sufficient resources

## 🔗 API Endpoints

### Document Management
- `POST /api/documents/upload` - Upload and process document
- `GET /api/documents/` - List all documents
- `GET /api/documents/{id}` - Get document details
- `DELETE /api/documents/{id}` - Delete document

### Pipeline Management
- `POST /api/pipeline/process/{id}` - Start processing (deprecated, use upload)
- `GET /api/pipeline/status/{id}` - Get processing status
- `GET /api/pipeline/status` - List all processing jobs
- `DELETE /api/pipeline/cancel/{id}` - Cancel processing

## 🎯 Next Steps

After successfully processing documents, you can:

1. **Query the indexed documents** using the chat API
2. **Build a search interface** to explore the documents
3. **Integrate with LangGraph** for more complex workflows
4. **Add document versioning** and update capabilities
5. **Implement document similarity search**

## 📚 Example Usage

```python
from core.data_processing_pipeline.orchestrator import PipelineOrchestrator

# Initialize orchestrator
orchestrator = PipelineOrchestrator(
    upload_dir="./data/uploads",
    weaviate_url="http://localhost:8080"
)

# Process a document
result = await orchestrator.process_document("doc-001", "research_paper.pdf")

# Check status
status = orchestrator.get_job_status("doc-001")
print(f"Status: {status.status}, Progress: {status.progress}%")
``` 