# Document Preprocessing with Docling-Serve

This project now includes automatic document preprocessing capabilities using [docling-serve](https://github.com/docling/docling-serve) to convert various document formats to markdown before ingestion.

## Features

- **Automatic Format Detection**: Automatically detects document types (PDF, DOCX, DOC, RTF, ODT, HTML, etc.)
- **Markdown Conversion**: Converts non-markdown documents to markdown format
- **Batch Processing**: Processes multiple documents concurrently
- **Fallback Support**: Falls back to original markdown-only processing if docling-serve is unavailable
- **Organized Output**: Stores converted documents in a `converted_to_markdown` subfolder

## Supported Document Formats

### Input Formats
- **Markdown**: `.md`, `.markdown`, `.txt` (processed directly)
- **Office Documents**: `.pdf`, `.docx`, `.doc`, `.rtf`, `.odt`, `.pages`
- **Web Formats**: `.html`, `.htm`, `.xml`
- **Spreadsheets**: `.csv`, `.xlsx`, `.xls`
- **E-books**: `.epub`

### Output Format
- All documents are converted to `.md` (Markdown) format

## Setup

### 1. Start the Services

```bash
# Start all services including docling-serve
docker-compose up -d

# Or start just the required services
docker-compose up -d postgres docling-serve
```

### 2. Verify Services

```bash
# Check if docling-serve is running
curl http://localhost:8000/health

# Check if PostgreSQL is running
docker-compose ps
```

## Usage

### Basic Ingestion with Preprocessing

```bash
# Run ingestion with automatic document preprocessing
python -m ingestion.ingest --documents documents/

# With custom docling-serve URL
python -m ingestion.ingest --documents documents/ --docling-url http://localhost:8000
```

### Document Preprocessing Only

```bash
# Convert documents to markdown without full ingestion
python -m ingestion.document_preprocessor --documents documents/

# Test the preprocessor
python test_document_preprocessor.py
```

### Command Line Options

```bash
python -m ingestion.ingest --help

Options:
  --documents, -d          Documents folder path (default: documents)
  --docling-url            Docling-serve URL (default: http://localhost:8000)
  --clean, -c              Clean existing data before ingestion
  --chunk-size             Chunk size for splitting documents
  --chunk-overlap          Chunk overlap size
  --no-semantic            Disable semantic chunking
  --no-entities            Disable entity extraction
  --fast, -f               Fast mode: skip knowledge graph building
  --verbose, -v            Enable verbose logging
```

## How It Works

### 1. Document Discovery
The system scans the documents folder and categorizes files:
- **Markdown files**: Processed directly
- **Other formats**: Queued for conversion

### 2. Automatic Conversion
Non-markdown documents are sent to docling-serve for conversion:
- Files are uploaded to the conversion service
- Converted markdown content is retrieved
- Results are saved to `documents/converted_to_markdown/`

### 3. Ingestion Pipeline
All documents (original + converted) are processed through the standard ingestion pipeline:
- Chunking and embedding
- Entity extraction
- Knowledge graph building
- Database storage

## File Organization

```
documents/
├── original_document.pdf          # Original PDF file
├── report.docx                    # Original DOCX file
├── converted_to_markdown/         # Converted markdown files
│   ├── original_document.md       # Converted from PDF
│   └── report.md                 # Converted from DOCX
└── existing_document.md           # Already in markdown format
```

## Configuration

### Environment Variables

```bash
# Optional: Override default docling-serve URL
DOCLING_URL=http://localhost:8000

# Optional: Override default documents folder
DOCUMENTS_FOLDER=documents
```

### Docker Compose Configuration

```yaml
services:
  docling-serve:
    image: docling/docling-serve:latest
    ports:
      - "8000:8000"
    environment:
      - DOCLING_SERVE_HOST=0.0.0.0
      - DOCLING_SERVE_PORT=8000
    volumes:
      - ./documents:/documents
      - ./documents/converted_to_markdown:/documents/converted_to_markdown
```

## Troubleshooting

### Docling-Serve Issues

```bash
# Check service status
docker-compose ps docling-serve

# Check logs
docker-compose logs docling-serve

# Restart service
docker-compose restart docling-serve
```

### Conversion Failures

1. **Check file format support**: Ensure your document format is supported
2. **Verify file integrity**: Corrupted files may fail conversion
3. **Check permissions**: Ensure the service can read/write to the documents folder
4. **Review logs**: Check both application and docling-serve logs

### Fallback Behavior

If docling-serve is unavailable, the system automatically falls back to:
- Processing only existing markdown files
- Skipping non-markdown documents
- Logging warnings about unavailable conversion service

## Performance Considerations

- **Concurrent Processing**: Document conversion happens concurrently for better performance
- **Caching**: Already converted documents are not re-converted
- **Resource Usage**: Large documents may require more memory and processing time
- **Network Latency**: Conversion time depends on docling-serve response time

## Advanced Usage

### Custom Conversion Options

```python
from ingestion.document_preprocessor import DocumentPreprocessor

async with DocumentPreprocessor("http://localhost:8000") as preprocessor:
    # Convert specific files
    result = await preprocessor.convert_document_to_markdown(
        "path/to/document.pdf",
        output_dir="custom_output"
    )
    
    # Batch conversion
    results = await preprocessor.convert_documents_batch([
        "doc1.pdf",
        "doc2.docx",
        "doc3.rtf"
    ])
```

### Integration with Custom Pipelines

```python
from ingestion.ingest import DocumentIngestionPipeline

pipeline = DocumentIngestionPipeline(
    config=config,
    documents_folder="documents",
    docling_url="http://custom-docling:8000"
)

# The pipeline automatically handles document preprocessing
results = await pipeline.ingest_documents()
```

## Contributing

To extend document format support:

1. Add new extensions to `supported_extensions` in `DocumentPreprocessor.find_document_files()`
2. Test with sample documents
3. Update this documentation
4. Consider adding format-specific metadata extraction

## License

This document preprocessing functionality is part of the main project and follows the same license terms.

