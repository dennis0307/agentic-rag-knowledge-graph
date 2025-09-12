#!/bin/bash

# Startup script for the agentic RAG knowledge graph project
# This script starts the required services for document preprocessing and ingestion

set -e

echo "🚀 Starting Agentic RAG Knowledge Graph Services"
echo "================================================"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

# Check if docker compose is available
if ! command -v docker compose &> /dev/null; then
    echo "❌ docker compose is not available. Please install docker compose and try again."
    exit 1
fi

echo "✅ Docker and docker compose are available"

# Create documents directory if it doesn't exist
if [ ! -d "documents" ]; then
    echo "📁 Creating documents directory..."
    mkdir -p documents
    echo "   Created: documents/"
fi

# Create converted_to_markdown subdirectory
if [ ! -d "documents/converted_to_markdown" ]; then
    echo "📁 Creating converted_to_markdown subdirectory..."
    mkdir -p documents/converted_to_markdown
    echo "   Created: documents/converted_to_markdown/"
fi

echo ""
echo "🔧 Starting services..."

# Start the services
docker compose up -d postgres docling-serve

echo ""
echo "⏳ Waiting for services to be ready..."

# Wait for PostgreSQL to be ready
echo "   Waiting for PostgreSQL..."
until docker compose exec -T postgres pg_isready -U user -d agentic_rag > /dev/null 2>&1; do
    sleep 2
done
echo "   ✅ PostgreSQL is ready"

# Wait for docling-serve to be ready
echo "   Waiting for docling-serve..."
until curl -s http://localhost:8000/health > /dev/null 2>&1; do
    sleep 2
done
echo "   ✅ Docling-serve is ready"

echo ""
echo "🎉 All services are running!"
echo ""
echo "📋 Service Status:"
docker compose ps
echo ""
echo "📚 Next steps:"
echo "   1. Place your documents in the 'documents/' folder"
echo "   2. Run ingestion: python -m ingestion.ingest"
echo "   3. Or test preprocessing: python test_document_preprocessor.py"
echo ""
echo "🔗 Service URLs:"
echo "   - PostgreSQL: localhost:5432"
echo "   - Docling-serve: http://localhost:8000"
echo "   - Neo4j (if started): http://localhost:7474"
echo ""
echo "📖 For more information, see DOCUMENT_PREPROCESSING.md"
echo ""
echo "To stop services: docker compose down"
echo "To view logs: docker compose logs -f"
