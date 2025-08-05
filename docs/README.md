# 🤖 Agentic RAG System

A sophisticated **Retrieval-Augmented Generation (RAG)** system with agentic capabilities, built with FastAPI, LlamaIndex, Weaviate, and modern web technologies.

## ✨ Features

### 🔍 **Advanced Document Processing**
- **LlamaIndex Integration**: Intelligent document parsing and chunking
- **Configurable Chunking**: Adjustable chunk size (256-4096 characters) for optimal retrieval
- **Multiple File Formats**: Support for PDF, DOCX, TXT, and Markdown files
- **Original Filename Tracking**: Maintains document source information

### 🧠 **Vector Embeddings & Semantic Search**
- **Sentence Transformers**: High-quality embeddings using `all-MiniLM-L6-v2`
- **Weaviate Vector Database**: Scalable vector storage and retrieval
- **Semantic Search**: Find relevant content using vector similarity
- **Fallback Mechanism**: Graceful degradation to simple storage if embeddings fail

### 🎯 **Interactive Web Interface**
- **Modern UI**: Clean, responsive design with real-time progress tracking
- **Document Upload**: Drag-and-drop file upload with chunk size configuration
- **Vector Database Explorer**: Browse collections, view embeddings, and test semantic search
- **Real-time Processing**: Live progress updates during document processing

### 🔧 **Developer-Friendly**
- **Docker Compose**: Complete containerized setup
- **API Documentation**: Auto-generated FastAPI docs at `/api/docs`
- **Comprehensive Logging**: Detailed logs for debugging and monitoring
- **Modular Architecture**: Clean separation of concerns

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Git

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/agentic-rag-system.git
cd agentic-rag-system
```

### 2. Start the System
```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps
```

### 3. Access the Application
- **Web Interface**: http://localhost:8000
- **API Documentation**: http://localhost:8000/api/docs
- **Health Check**: http://localhost:8000/api/health

## 📁 Project Structure

```
agentic-rag-system/
├── backend/
│   ├── app/
│   │   ├── api/           # FastAPI routes
│   │   ├── config.py      # Application settings
│   │   └── main.py        # FastAPI application
│   └── core/
│       └── data_processing_pipeline/
│           ├── loader.py              # Document loading
│           ├── processor.py           # Document processing
│           ├── simple_indexer.py      # Simple storage
│           ├── simple_embeddings_indexer.py  # Embeddings storage
│           └── orchestrator.py        # Pipeline orchestration
├── frontend/
│   ├── static/
│   │   ├── css/           # Stylesheets
│   │   └── js/            # JavaScript
│   └── templates/         # HTML templates
├── docs/                  # Documentation
│   ├── README.md          # Complete documentation
│   ├── CONTRIBUTING.md    # Contributing guidelines
│   ├── CHANGELOG.md       # Version history
│   ├── CHUNK_SIZE_GUIDE.md # Chunk size optimization
│   ├── EMBEDDINGS_SUMMARY.md # Embeddings details
│   └── PIPELINE_README.md # Technical pipeline docs
├── data/                  # Upload directory
├── docker-compose.yml     # Service orchestration
└── requirements.txt       # Python dependencies
```

## 🎮 Usage

### Document Upload & Processing

1. **Navigate to the Document Upload tab**
2. **Configure chunk size**:
   - **Small (256)**: High precision, granular retrieval
   - **Medium (1024)**: Balanced precision and recall
   - **Large (2048+)**: Better context, lower precision
3. **Upload your document** (PDF, DOCX, TXT, MD)
4. **Monitor progress** in real-time
5. **View results** in the Vector Database Explorer

### Vector Database Explorer

- **Browse Collections**: See all processed documents
- **View Embeddings**: Examine vector representations
- **Test Semantic Search**: Query your documents
- **Collection Details**: Deep dive into specific documents

### API Usage

```python
import requests

# Upload a document
with open('document.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/documents/upload',
        files={'file': f},
        data={'chunk_size': 1024, 'chunk_overlap': 200}
    )

# Search documents
response = requests.post(
    'http://localhost:8000/api/database/search/semantic',
    json={'query': 'your search query', 'collection_name': 'Document123'}
)
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file based on `env.example`:

```bash
# Weaviate Configuration
WEAVIATE_URL=http://localhost:8080
WEAVIATE_API_KEY=your_weaviate_api_key_here

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral

# Application Configuration
DEBUG=False
LOG_LEVEL=INFO
UPLOAD_DIR=./data/uploads

# Embedding Configuration
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
CHUNK_SIZE=1024
CHUNK_OVERLAP=200
```

### Chunk Size Optimization

The system supports dynamic chunk size configuration:

| Chunk Size | Use Case | Precision | Context |
|------------|----------|-----------|---------|
| 256-512    | Specific facts, Q&A | High | Low |
| 1024       | General queries | Medium | Medium |
| 2048+      | Complex analysis | Low | High |

## 🔧 Development

### Local Development Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp env.example .env
# Edit .env with your settings

# Run the application
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

### Running Tests

```bash
# Run basic tests
pytest backend/tests/

# Test the complete pipeline
python chunk_size_experiment.py
```

## 📊 Architecture

### System Components

1. **FastAPI Backend**: RESTful API with async processing
2. **LlamaIndex**: Document parsing and chunking
3. **Sentence Transformers**: Embedding generation
4. **Weaviate**: Vector database for semantic search
5. **Ollama**: Local LLM for chat functionality
6. **Modern Frontend**: Responsive web interface

### Data Flow

```
Document Upload → LlamaIndex Processing → Embedding Generation → Weaviate Storage → Semantic Search
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **LlamaIndex**: For document processing capabilities
- **Weaviate**: For vector database functionality
- **Sentence Transformers**: For high-quality embeddings
- **FastAPI**: For the excellent web framework

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/agentic-rag-system/issues)
- **Documentation**: Check the `/api/docs` endpoint for API documentation
- **Examples**: See `CHUNK_SIZE_GUIDE.md` for usage examples

---

**Made with ❤️ for the AI/ML community** 