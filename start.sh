#!/bin/bash

# Quick start script for Agentic RAG System

echo "🚀 Starting Agentic RAG System..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Create necessary directories
mkdir -p data/uploads logs

# Start services
echo "🐳 Starting services with Docker Compose..."
docker-compose up -d

echo "⏳ Waiting for services to start..."
sleep 10

echo ""
echo "🎉 System is starting up!"
echo ""
echo "📱 Access your application:"
echo "   Web UI: http://localhost:8000"
echo "   API Docs: http://localhost:8000/api/docs"
echo ""
echo "📊 Monitor logs:"
echo "   docker-compose logs -f app"
echo ""
echo "🛑 Stop the system:"
echo "   docker-compose down" 