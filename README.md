# 🤖 Agentic RAG System

A sophisticated **Retrieval-Augmented Generation (RAG)** system with agentic capabilities, built with FastAPI, LlamaIndex, Weaviate, and modern web technologies.

## 🚀 Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/agentic-rag-system.git
cd agentic-rag-system

# Start the system
docker-compose up -d

# Access the application
# Web Interface: http://localhost:8000
# API Docs: http://localhost:8000/api/docs
```

## ✨ Key Features

- **🔍 Advanced Document Processing**: LlamaIndex integration with configurable chunking
- **🧠 Vector Embeddings**: Sentence transformers with Weaviate storage
- **🎯 Interactive Web Interface**: Modern UI with real-time progress tracking
- **🔧 Developer-Friendly**: Docker Compose, comprehensive API, modular architecture

## 📚 Documentation

All documentation is organized in the [`docs/`](docs/) folder:

- **[📖 README.md](docs/README.md)** - Complete project documentation
- **[🔧 CONTRIBUTING.md](docs/CONTRIBUTING.md)** - How to contribute
- **[📝 CHANGELOG.md](docs/CHANGELOG.md)** - Version history
- **[📊 CHUNK_SIZE_GUIDE.md](docs/CHUNK_SIZE_GUIDE.md)** - Chunk size optimization guide
- **[🧠 EMBEDDINGS_SUMMARY.md](docs/EMBEDDINGS_SUMMARY.md)** - Embeddings implementation details
- **[⚙️ PIPELINE_README.md](docs/PIPELINE_README.md)** - Technical pipeline documentation

## 🏗️ Architecture

```
Document Upload → LlamaIndex Processing → Embedding Generation → Weaviate Storage → Semantic Search
```

## 🛠️ Tech Stack

- **Backend**: FastAPI, Python 3.11, LlamaIndex
- **Vector DB**: Weaviate with sentence-transformers
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Containerization**: Docker & Docker Compose
- **LLM**: Ollama with Mistral model

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](docs/CONTRIBUTING.md) for guidelines.

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file for details.

---

**Made with ❤️ for the AI/ML community**

[📖 Full Documentation](docs/README.md) | [🐛 Report Issues](https://github.com/yourusername/agentic-rag-system/issues) | [💬 Discussions](https://github.com/yourusername/agentic-rag-system/discussions) 