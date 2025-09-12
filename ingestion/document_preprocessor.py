"""
Document preprocessing service using docling-serve for converting various formats to markdown.
"""

import os
import asyncio
import logging
import aiohttp
import aiofiles
from pathlib import Path
from typing import List, Dict, Any, Optional
from urllib.parse import urljoin
import mimetypes
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class DocumentPreprocessor:
    """Service for preprocessing documents using docling-serve."""
    
    def __init__(self, docling_url: str = "http://localhost:5001"):
        """
        Initialize document preprocessor.
        
        Args:
            docling_url: URL of the docling-serve instance
        """
        self.docling_url = docling_url.rstrip('/')
        self.session: Optional[aiohttp.ClientSession] = None
    
    async def __aenter__(self):
        """Async context manager entry."""
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()
    
    async def check_docling_health(self) -> bool:
        """Check if docling-serve is healthy."""
        try:
            if not self.session:
                self.session = aiohttp.ClientSession()
            
            async with self.session.get(f"{self.docling_url}/health") as response:
                return response.status == 200
        except Exception as e:
            logger.warning(f"Failed to check docling health: {e}")
            return False
    
    async def convert_document_to_markdown(
        self, 
        file_path: str, 
        output_dir: str = "documents/converted_to_markdown"
    ) -> Optional[str]:
        """
        Convert a document to markdown using docling-serve.
        
        Args:
            file_path: Path to the document file
            output_dir: Directory to save converted markdown files
            
        Returns:
            Path to the converted markdown file, or None if conversion failed
        """
        if not await self.check_docling_health():
            logger.error("Docling-serve is not available")
            return None
        
        try:
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            # Determine file type
            mime_type, _ = mimetypes.guess_type(file_path)
            if not mime_type:
                logger.warning(f"Could not determine MIME type for {file_path}")
                return None
            
            # Check if file is already markdown
            if mime_type in ['text/markdown', 'text/plain']:
                logger.info(f"File {file_path} is already markdown, skipping conversion")
                return file_path
            
            # Prepare the file for upload
            file_name = os.path.basename(file_path)
            base_name = os.path.splitext(file_name)[0]
            output_path = os.path.join(output_dir, f"{base_name}.md")
            
            # Check if already converted
            if os.path.exists(output_path):
                logger.info(f"File already converted: {output_path}")
                return output_path
            
            #  # Upload and convert file
            logger.info(f"Converting {file_path} to markdown...")
            
            # For aiohttp 3.x, we need to use FormData
            from aiohttp import FormData
            
            # Prepare conversion parameters
            parameters = {
                "from_formats": ["docx", "pptx", "html", "image", "pdf", "asciidoc", "md", "xlsx"],
                "to_formats": ["md"],
                "image_export_mode": "placeholder",
                "do_ocr": True,
                "force_ocr": False,
                "ocr_engine": "easyocr",
                "ocr_lang": ["en"],
                "pdf_backend": "dlparse_v2",
                "table_mode": "fast",
                "abort_on_error": False,
            }
            
            form_data = FormData()
            form_data.add_field('files', 
                              open(file_path, 'rb'),
                              filename=file_name,
                              content_type=mime_type)
            
            # Add parameters
            for key, value in parameters.items():
                if isinstance(value, list):
                    for item in value:
                        form_data.add_field(key, str(item))
                else:
                    form_data.add_field(key, str(value))
            
            async with self.session.post(
                f"{self.docling_url}/v1/convert/file",
                data=form_data
            ) as response:
                if response.status == 200:
                    # Parse JSON response
                    try:
                        data = await response.json()
                        # Extract markdown content from response
                        if 'document' in data and 'md_content' in data['document']:
                            content = data['document']['md_content']
                        else:   
                            # Fallback to text if JSON structure is different
                            content = await response.text()
                        
                        # Save converted content
                        async with aiofiles.open(output_path, 'w', encoding='utf-8') as f:
                            await f.write(content)
                        
                        logger.info(f"Successfully converted {file_path} to {output_path}")
                        return output_path
                    except Exception as json_error:
                        logger.warning(f"Failed to parse JSON response, using text: {json_error}")
                        # Fallback to text response
                        content = await response.text()
                        async with aiofiles.open(output_path, 'w', encoding='utf-8') as f:
                            await f.write(content)
                        return output_path
                else:
                    error_text = await response.text()
                    logger.error(f"Failed to convert {file_path}: {response.status} - {error_text}")
                    raise Exception(f"Failed to convert {file_path}: {response.status} - {error_text}")
        except Exception as e:
            logger.error(f"Error converting {file_path}: {e}")
            return None
        
    async def convert_documents_batch(
        self, 
        file_paths: List[str], 
        output_dir: str = "documents/converted_to_markdown"
    ) -> Dict[str, str]:
        """
        Convert multiple documents to markdown.
        
        Args:
            file_paths: List of file paths to convert
            output_dir: Directory to save converted markdown files
            
        Returns:
            Dictionary mapping original file paths to converted markdown paths
        """
        if not await self.check_docling_health():
            logger.error("Docling-serve is not available")
            return {}
        
        results = {}
        tasks = []
        
        for file_path in file_paths:
            task = self.convert_document_to_markdown(file_path, output_dir)
            tasks.append((file_path, task))
        
        # Process conversions concurrently
        for file_path, task in tasks:
            try:
                converted_path = await task
                if converted_path:
                    results[file_path] = converted_path
            except Exception as e:
                logger.error(f"Failed to convert {file_path}: {e}")
        
        return results
    
    def find_document_files(self, documents_folder: str) -> Dict[str, List[str]]:
        """
        Find all document files and categorize them by type.
        
        Args:
            documents_folder: Path to documents folder
            
        Returns:
            Dictionary with 'markdown' and 'other' document lists
        """
        if not os.path.exists(documents_folder):
            logger.error(f"Documents folder not found: {documents_folder}")
            return {'markdown': [], 'other': []}
        
        markdown_files = []
        other_files = []
        
        # Supported markdown formats
        markdown_extensions = {'.md', '.markdown', '.txt'}
        
        # Supported document formats for conversion
        supported_extensions = {
            '.pdf', '.docx', '.doc', '.rtf', '.odt', '.pages',
            '.epub', '.html', '.htm', '.xml', '.csv', '.xlsx', '.xls'
        }
        
        for root, dirs, files in os.walk(documents_folder):
            for file in files:
                file_path = os.path.join(root, file)
                ext = os.path.splitext(file)[1].lower()
                
                if ext in markdown_extensions:
                    markdown_files.append(file_path)
                elif ext in supported_extensions:
                    other_files.append(file_path)
        
        return {
            'markdown': sorted(markdown_files),
            'other': sorted(other_files)
        }
    
    async def ensure_markdown_documents(
        self, 
        documents_folder: str = "documents"
    ) -> List[str]:
        """
        Ensure all documents are available in markdown format.
        
        Args:
            documents_folder: Path to documents folder
            
        Returns:
            List of all available markdown file paths
        """
        # Find all documents
        doc_categories = self.find_document_files(documents_folder)
        markdown_files = doc_categories['markdown']
        other_files = doc_categories['other']
        
        if not markdown_files and not other_files:
            logger.warning(f"No documents found in {documents_folder}")
            return []
        
        # Convert non-markdown documents if any exist
        if other_files:
            logger.info(f"Found {len(other_files)} non-markdown documents, attempting to convert to markdown...")
            try:
                converted_files = await self.convert_documents_batch(other_files)
                
                # Add converted files to markdown list
                for original_path, converted_path in converted_files.items():
                    if converted_path not in markdown_files:
                        markdown_files.append(converted_path)
            except Exception as e:
                logger.warning(f"Document conversion failed, will only process existing markdown files: {e}")
                logger.info("To convert documents, ensure docling-serve is running and accessible")
        
        logger.info(f"Total markdown documents available: {len(markdown_files)}")
        return markdown_files


async def main():
    """Test the document preprocessor."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Convert documents to markdown using docling-serve")
    parser.add_argument("--documents", "-d", default="documents", help="Documents folder path")
    parser.add_argument("--docling-url", default="http://localhost:5001", help="Docling-serve URL")
    parser.add_argument("--verbose", "-v", action="store_true", help="Enable verbose logging")
    
    args = parser.parse_args()
    
    # Configure logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    async with DocumentPreprocessor(args.docling_url) as preprocessor:
        # Check health
        if not await preprocessor.check_docling_health():
            print("❌ Docling-serve is not available. Make sure it's running.")
            return
        
        print("✅ Docling-serve is healthy")
        
        # Find and convert documents
        markdown_files = await preprocessor.ensure_markdown_documents(args.documents)
        
        print(f"\n📚 Found {len(markdown_files)} markdown documents:")
        for file_path in markdown_files:
            print(f"  - {file_path}")


if __name__ == "__main__":
    asyncio.run(main())
