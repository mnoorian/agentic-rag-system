# Contributing to Agentic RAG System

Thank you for your interest in contributing to the Agentic RAG System! This document provides guidelines and information for contributors.

## 🤝 How to Contribute

### Reporting Bugs

1. **Check existing issues** to see if the bug has already been reported
2. **Create a new issue** with:
   - Clear description of the problem
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (OS, Python version, etc.)

### Suggesting Features

1. **Check existing issues** to see if the feature has already been suggested
2. **Create a new issue** with:
   - Clear description of the feature
   - Use cases and benefits
   - Implementation suggestions (if any)

### Code Contributions

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/your-feature-name`
3. **Make your changes** following the coding standards below
4. **Test your changes** thoroughly
5. **Commit your changes** with clear commit messages
6. **Push to your fork** and create a Pull Request

## 📋 Development Setup

### Prerequisites

- Python 3.11+
- Docker and Docker Compose
- Git

### Local Development

```bash
# Clone your fork
git clone https://github.com/yourusername/agentic-rag-system.git
cd agentic-rag-system

# Install dependencies
pip install -r requirements.txt
pip install pytest pytest-asyncio flake8 black isort

# Set up environment
cp env.example .env
# Edit .env with your settings

# Start services
docker-compose up -d weaviate ollama

# Run the application
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest backend/tests/ -v

# Run specific test file
pytest backend/tests/test_basic.py -v

# Run with coverage
pytest backend/tests/ --cov=backend --cov-report=html
```

### Code Quality Checks

```bash
# Lint with flake8
flake8 backend/ --count --select=E9,F63,F7,F82 --show-source --statistics
flake8 backend/ --count --exit-zero --max-complexity=10 --max-line-length=79 --statistics

# Check code formatting
black --check backend/

# Check import sorting
isort --check-only backend/

# Auto-fix formatting
black backend/
isort backend/
```

## 📝 Coding Standards

### Python Code

- **Line length**: Maximum 79 characters
- **Indentation**: 4 spaces (no tabs)
- **Imports**: Use absolute imports, sorted with isort
- **Docstrings**: Use Google-style docstrings
- **Type hints**: Use type hints for function parameters and return values

### Example Code Style

```python
from typing import List, Optional
from loguru import logger

from backend.app.models import Document


async def process_document(
    document_id: str, 
    filename: str,
    chunk_size: int = 1024
) -> Optional[Document]:
    """Process a document through the pipeline.
    
    Args:
        document_id: Unique identifier for the document
        filename: Name of the uploaded file
        chunk_size: Size of text chunks to create
        
    Returns:
        Processed document object or None if processing fails
        
    Raises:
        ValueError: If document_id is empty
    """
    if not document_id:
        raise ValueError("document_id cannot be empty")
        
    logger.info(f"Processing document {document_id}: {filename}")
    
    # Your implementation here
    return document
```

### Frontend Code

- **JavaScript**: Use modern ES6+ features
- **CSS**: Use consistent naming conventions
- **HTML**: Semantic HTML with proper accessibility

## 🏗️ Architecture Guidelines

### Backend Structure

```
backend/
├── app/
│   ├── api/           # API routes (one file per resource)
│   ├── config.py      # Configuration management
│   ├── main.py        # FastAPI application
│   └── models.py      # Pydantic models
└── core/
    └── data_processing_pipeline/
        ├── loader.py              # Document loading
        ├── processor.py           # Document processing
        ├── simple_indexer.py      # Simple storage
        ├── simple_embeddings_indexer.py  # Embeddings storage
        └── orchestrator.py        # Pipeline orchestration
```

### Adding New Features

1. **API Routes**: Add to `backend/app/api/`
2. **Business Logic**: Add to `backend/core/`
3. **Models**: Add to `backend/app/models.py`
4. **Frontend**: Add to `frontend/static/js/` and `frontend/templates/`

## 🔍 Code Review Process

### Pull Request Guidelines

1. **Clear title** describing the change
2. **Detailed description** of what was changed and why
3. **Screenshots** for UI changes
4. **Tests** for new functionality
5. **Documentation** updates if needed

### Review Checklist

- [ ] Code follows style guidelines
- [ ] Tests pass
- [ ] No new linting errors
- [ ] Documentation updated
- [ ] No breaking changes (or clearly documented)

## 🚀 Release Process

### Versioning

We use [Semantic Versioning](https://semver.org/):
- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Steps

1. **Update version** in `pyproject.toml`
2. **Update CHANGELOG.md** with changes
3. **Create release** on GitHub
4. **Tag release** with version number

## 📞 Getting Help

- **Issues**: [GitHub Issues](https://github.com/yourusername/agentic-rag-system/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/agentic-rag-system/discussions)
- **Documentation**: Check `/api/docs` for API documentation

## 🙏 Recognition

Contributors will be recognized in:
- **README.md** contributors section
- **Release notes**
- **GitHub contributors** page

Thank you for contributing to the Agentic RAG System! 🚀 