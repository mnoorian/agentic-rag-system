#!/bin/bash

# Agentic RAG System Setup Script

set -e

echo "🚀 Setting up Agentic RAG System..."

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p data/uploads logs

# Set proper permissions
chmod 755 data logs

# Check available memory
echo "💾 Checking system resources..."
total_mem=$(free -m | awk 'NR==2{printf "%.0f", $2}')
if [ "$total_mem" -lt 8000 ]; then
    echo "⚠️  Warning: Less than 8GB RAM detected. The system may run slowly."
    echo "   Available: ${total_mem}MB, Recommended: 8192MB"
fi

# Check available disk space
free_space=$(df . | awk 'NR==2{printf "%.0f", $4}')
if [ "$free_space" -lt 10240 ]; then
    echo "⚠️  Warning: Less than 10GB free space detected."
    echo "   Available: ${free_space}MB, Recommended: 10240MB"
fi

echo "🐳 Starting services with Docker Compose..."
docker-compose up -d

echo "⏳ Waiting for services to start..."
sleep 30

# Check service health
echo "🔍 Checking service health..."

# Check FastAPI app
if curl -f http://localhost:8000/api/health &> /dev/null; then
    echo "✅ FastAPI application is running"
else
    echo "❌ FastAPI application is not responding"
fi

# Check Weaviate
if curl -f http://localhost:8080/v1/.well-known/ready &> /dev/null; then
    echo "✅ Weaviate is running"
else
    echo "❌ Weaviate is not responding"
fi

# Check Ollama
if curl -f http://localhost:11434/api/tags &> /dev/null; then
    echo "✅ Ollama is running"
else
    echo "❌ Ollama is not responding"
fi

echo ""
echo "🎉 Setup complete!"
echo ""
echo "📱 Access your application:"
echo "   Web UI: http://localhost:8000"
echo "   API Docs: http://localhost:8000/api/docs"
echo "   Weaviate: http://localhost:8080"
echo ""
echo "📋 Next steps:"
echo "   1. Open http://localhost:8000 in your browser"
echo "   2. Upload some documents (PDF, TXT, DOCX, MD)"
echo "   3. Wait for processing to complete"
echo "   4. Start chatting with your data!"
echo ""
echo "📊 Monitor logs:"
echo "   docker-compose logs -f app"
echo ""
echo "🛑 Stop the system:"
echo "   docker-compose down" 