# Agentic RAG with Knowledge Graph - Project Plan

## Project Overview

This project builds an AI agent system that combines traditional RAG (Retrieval Augmented Generation) with knowledge graph capabilities to analyze and provide insights about big tech companies and their AI initiatives. The system uses PostgreSQL with pgvector for vector search and Neo4j (via Graphiti) for knowledge graph operations.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    API Layer                             │
│  ┌─────────────────┐        ┌────────────────────┐     │
│  │   FastAPI       │        │   Streaming SSE    │     │
│  │   Endpoints     │        │   Responses        │     │
│  └────────┬────────┘        └────────────────────┘     │
│           │                                              │
├───────────┴──────────────────────────────────────────────┤
│                    Agent Layer                           │
│  ┌─────────────────┐        ┌────────────────────┐     │
│  │  Pydantic AI    │        │   Agent Tools      │     │
│  │    Agent        │◄──────►│  - Vector Search   │     │
│  └────────┬────────┘        │  - Graph Search    │     │
│           │                 │  - Doc Retrieval   │     │
│           │                 └────────────────────┘     │
├───────────┴──────────────────────────────────────────────┤
│                Document Preprocessing Layer               │
│  ┌─────────────────┐        ┌────────────────────┐     │
│  │  Document       │        │   Format Support   │     │
│  │  Preprocessor   │◄──────►│  - PDF, DOCX, DOC  │     │
│  │  (docling)      │        │  - RTF, ODT, HTML  │     │
│  └────────┬────────┘        │  - CSV, XLSX, EPUB │     │
│           │                 └────────────────────┘     │
├───────────┴──────────────────────────────────────────────┤
│                  Storage Layer                           │
│  ┌─────────────────┐        ┌────────────────────┐     │
│  │   PostgreSQL    │        │      Neo4j         │     │
│  │   + pgvector    │        │   (via Graphiti)   │     │
│  └─────────────────┘        └────────────────────┘     │
└─────────────────────────────────────────────────────────┘
```

## Core Components

### 1. Agent System (`/agent`)
- **agent.py**: Main Pydantic AI agent with system prompts and configuration
- **tools.py**: All agent tools for RAG and knowledge graph operations
- **prompts.py**: System prompts controlling agent tool selection behavior
- **api.py**: FastAPI endpoints with streaming support and tool usage extraction
- **db_utils.py**: PostgreSQL database utilities and connection management
- **graph_utils.py**: Neo4j/Graphiti utilities with OpenAI-compatible client configuration
- **models.py**: Pydantic models for data validation including ToolCall tracking
- **providers.py**: Flexible LLM provider abstraction supporting multiple backends

### 2. Ingestion System (`/ingestion`)
- **ingest.py**: Main ingestion script to process documents with automatic preprocessing
- **chunker.py**: Semantic chunking implementation
- **embedder.py**: Document embedding generation
- **graph_builder.py**: Knowledge graph construction from documents
- **cleaner.py**: Database cleanup utilities
- **document_preprocessor.py**: **NEW** - Multi-format document conversion service

### 3. Document Preprocessing System (`/ingestion`)
- **DocumentPreprocessor**: **NEW** - Service for converting various document formats to markdown
- **Format Support**: **NEW** - PDF, DOCX, DOC, RTF, ODT, HTML, CSV, XLSX, EPUB
- **Automatic Detection**: **NEW** - Smart categorization of markdown vs. other formats
- **Batch Processing**: **NEW** - Concurrent document conversion for performance
- **Fallback Support**: **NEW** - Graceful degradation when conversion service is unavailable

### 4. Database Schema (`/sql`)
- **schema.sql**: PostgreSQL schema with pgvector
- **migrations/**: Database migration scripts

### 5. Tests (`/tests`)
- Comprehensive unit and integration tests
- Mocked external dependencies
- Test fixtures and utilities
- **NEW**: Document preprocessing tests with various formats

### 6. CLI Interface (`/cli.py`)
- Interactive command-line interface for the agent
- Real-time streaming with Server-Sent Events
- Tool usage visibility showing agent reasoning
- Session management and conversation context

### 7. Infrastructure & Tooling
- **docker-compose.yml**: **UPDATED** - Added docling-serve container for document conversion
- **start_services.sh**: **NEW** - Automated service startup and health checking
- **DOCUMENT_PREPROCESSING.md**: **NEW** - Comprehensive preprocessing documentation
- **test_document_preprocessor.py**: **NEW** - Testing and validation script

## Technical Stack

### Core Technologies
- **Python 3.11+**: Primary language
- **Pydantic AI**: Agent framework
- **FastAPI**: API framework
- **PostgreSQL + pgvector**: Vector database
- **Neo4j + Graphiti**: Knowledge graph
- **Flexible LLM Providers**: OpenAI, Ollama, OpenRouter, Gemini

### Document Processing Technologies
- **docling-serve**: **NEW** - Document conversion service for multiple formats
- **aiohttp**: **NEW** - Async HTTP client for conversion service communication
- **aiofiles**: **NEW** - Async file operations for document handling
- **mimetypes**: **NEW** - Automatic file type detection

### Key Libraries
- **asyncpg**: PostgreSQL async driver
- **httpx**: Async HTTP client
- **python-dotenv**: Environment management
- **pytest + pytest-asyncio**: Testing
- **black + ruff**: Code formatting/linting

## Design Principles

### 1. Modularity
- Clear separation of concerns
- Reusable components
- Clean dependency injection
- **NEW**: Document preprocessing as separate, pluggable service

### 2. Type Safety
- Comprehensive type hints
- Pydantic models for validation
- Dataclasses for dependencies

### 3. Async-First
- All database operations async
- Concurrent processing where applicable
- Proper resource management
- **NEW**: Concurrent document conversion for better performance

### 4. Error Handling
- Graceful degradation
- Comprehensive logging
- User-friendly error messages
- **NEW**: Fallback support when preprocessing service is unavailable

### 5. Testing
- Unit tests for all components
- Integration tests for workflows
- Mocked external dependencies
- **NEW**: Comprehensive testing of document preprocessing pipeline

## Key Features

### 1. Hybrid Search
- Vector similarity search for semantic queries
- Knowledge graph traversal for relationship queries
- Combined results with intelligent ranking

### 2. Document Management
- Semantic chunking for optimal retrieval
- Metadata preservation
- Full document retrieval capability
- **NEW**: Universal document format support (PDF, DOCX, DOC, RTF, ODT, HTML, CSV, XLSX, EPUB)
- **NEW**: Automatic format detection and conversion
- **NEW**: Organized file structure with converted_to_markdown subfolder

### 3. Knowledge Graph
- Entity and relationship extraction
- Temporal data handling
- Graph-based reasoning

### 4. API Capabilities
- Streaming responses (SSE)
- Session management
- File attachment support

### 5. Flexible Provider System
- Multiple LLM providers (OpenAI, Ollama, OpenRouter, Gemini)
- Environment-based provider switching
- Separate models for different tasks (chat vs ingestion)
- OpenAI-compatible API interface
- Graphiti with custom OpenAI-compatible clients (OpenAIClient, OpenAIEmbedder)

### 6. Agent Transparency
- Tool usage tracking and display in API responses
- CLI with real-time tool visibility
- Configurable agent behavior via system prompt
- Clear reasoning process exposure

### 7. Document Preprocessing Pipeline
- **NEW**: Automatic format detection and categorization
- **NEW**: Batch processing with concurrent conversion
- **NEW**: Smart caching to avoid re-converting documents
- **NEW**: Fallback to markdown-only processing when needed
- **NEW**: Clean file organization and management

## Implementation Strategy

### Phase 1: Foundation
1. Set up project structure
2. Configure PostgreSQL and Neo4j
3. Implement database utilities
4. Create base models

### Phase 2: Core Agent
1. Build Pydantic AI agent
2. Implement RAG tools
3. Implement knowledge graph tools
4. Create prompts and configurations

### Phase 3: API Layer
1. Set up FastAPI application
2. Implement streaming endpoints
3. Add error handling
4. Create health checks

### Phase 4: Ingestion System
1. Build semantic chunker
2. Implement document processor
3. Create knowledge graph builder
4. Add cleanup utilities

### Phase 5: Document Preprocessing & Format Support
1. **NEW**: Integrate docling-serve container
2. **NEW**: Build DocumentPreprocessor service
3. **NEW**: Implement multi-format support
4. **NEW**: Add automatic conversion pipeline
5. **NEW**: Create fallback mechanisms

### Phase 6: Testing & Documentation
1. Write comprehensive tests
2. Create detailed README
3. Generate API documentation
4. Add usage examples
5. **NEW**: Test document preprocessing with various formats
6. **NEW**: Validate conversion quality and performance

## Configuration

### Environment Variables
```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/agentic_rag
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password

# LLM Configuration  
LLM_PROVIDER=openai  # openai, ollama, openrouter, gemini
LLM_BASE_URL=https://api.openai.com/v1
LLM_API_KEY=sk-...
LLM_CHOICE=gpt-4.1-mini
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
INGESTION_LLM_CHOICE=gpt-4.1-nano

# Document Preprocessing
DOCLING_URL=http://localhost:8000  # **NEW**: Docling-serve service URL
DOCUMENTS_FOLDER=documents          # **NEW**: Documents directory path

# Application
APP_ENV=development
LOG_LEVEL=INFO
APP_PORT=8058
```

### Database Schema
- **documents**: Store document metadata
- **chunks**: Store document chunks with embeddings
- **sessions**: Manage conversation sessions
- **messages**: Store conversation history

### Docker Services
```yaml
services:
  postgres:          # PostgreSQL with pgvector
  neo4j:            # Neo4j for knowledge graph
  docling-serve:    # **NEW**: Document conversion service
```

## Security Considerations
- Environment-based configuration
- No hardcoded credentials
- Input validation at all layers
- SQL injection prevention
- Rate limiting on API
- **NEW**: Secure file handling in document preprocessing

## Performance Optimizations
- Connection pooling for databases
- Embedding caching
- Batch processing for ingestion
- Indexed vector searches
- Async operations throughout
- **NEW**: Concurrent document conversion
- **NEW**: Smart caching for converted documents
- **NEW**: Batch file processing

## Monitoring & Logging
- Structured logging with context
- Performance metrics
- Error tracking
- Usage analytics
- **NEW**: Document conversion metrics and error tracking

## Future Enhancements
- ✅ ~~Multi-model support~~ (Completed - Flexible provider system)
- ✅ ~~Multi-format document support~~ (Completed - Document preprocessing pipeline)
- Advanced reranking algorithms
- Real-time document updates
- GraphQL API option
- Web UI for exploration
- Additional LLM providers (Anthropic Claude direct, Cohere, etc.)
- Embedding provider diversity (Voyage, Cohere embeddings)
- Model performance optimization and caching
- **NEW**: Additional document format support (PowerPoint, Visio, etc.)
- **NEW**: Document preprocessing quality metrics and optimization
- **NEW**: Custom conversion rules and templates