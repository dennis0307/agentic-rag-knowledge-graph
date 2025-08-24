#!/usr/bin/env python3
"""
Test script for the document preprocessor.
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the project root to the path (go up two levels from tests/ingestion/)
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from ingestion.document_preprocessor import DocumentPreprocessor
from ingestion.ingest import IngestionConfig


async def test_document_preprocessor():
    """Test the document preprocessor functionality."""
    
    # use existing documents folder to test
    test_docs_dir = "documents"

    # define ingestion config
    ingestion_config = IngestionConfig(
        chunk_size=1000,
        chunk_overlap=200,
        use_semantic_chunking=True,
        extract_entities=True
    )
    
    # Create a test markdown file
    test_md_file = os.path.join(test_docs_dir, "test.md")
    with open(test_md_file, "w") as f:
        f.write("# Test Document\n\nThis is a test markdown document.")
    
    # Create a test text file
    test_txt_file = os.path.join(test_docs_dir, "test.txt")
    with open(test_txt_file, "w") as f:
        f.write("This is a test text document.")
    
    print("🧪 Testing Document Preprocessor")
    print("=" * 50)
    
    # Test with docling-serve
    print("\n1. Testing with docling-serve...")
    async with DocumentPreprocessor() as preprocessor:
        # Check health
        health_status = await preprocessor.check_docling_health()
        print(f"   Docling-serve health: {'✅ Healthy' if health_status else '❌ Unavailable'}")
        
        if health_status:
            # Test document categorization
            doc_categories = preprocessor.find_document_files(test_docs_dir)
            print(f"   Markdown files found: {len(doc_categories['markdown'])}")
            print(f"   Other files found: {len(doc_categories['other'])}")
            
            # Test markdown document ensuring
            markdown_files = await preprocessor.ensure_markdown_documents(test_docs_dir)
            print(f"   Total markdown documents available: {len(markdown_files)}")
            
            for file_path in markdown_files:
                print(f"     - {file_path}")
        else:
            print("   ⚠️  Skipping document processing tests (docling-serve unavailable)")
    
    # Test without docling-serve (fallback)
    print("\n2. Testing fallback functionality...")
    async with DocumentPreprocessor() as preprocessor:
        # This should fall back to the original method
        markdown_files = await preprocessor.ensure_markdown_documents(test_docs_dir)
        print(f"   Fallback markdown files found: {len(markdown_files)}")
        
        for file_path in markdown_files:
            print(f"     - {file_path}")
    
    # Cleanup
    print("\n3. Cleaning up test files...")
    for file_path in [test_md_file, test_txt_file]:
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"   Removed: {file_path}")
    
    print("\n✅ Document preprocessor test completed!")


if __name__ == "__main__":
    asyncio.run(test_document_preprocessor())
