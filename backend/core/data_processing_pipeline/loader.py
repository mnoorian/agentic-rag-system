"""Document loader component for the data pipeline."""

from pathlib import Path
from typing import List
from llama_index.core import Document
from llama_index.readers.file import PDFReader, DocxReader
from loguru import logger


class DocumentLoader:
    """Handles loading of various document types using LlamaIndex."""
    
    def __init__(self, upload_dir: str):
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
    
    async def load_document(self, file_path: str, filename: str) -> List[Document]:
        """Load a document and return LlamaIndex Document objects."""
        try:
            file_path = Path(file_path)
            file_extension = file_path.suffix.lower()
            
            logger.info(f"Loading document: {filename} ({file_extension})")
            
            if file_extension == '.pdf':
                return await self._load_pdf(file_path)
            elif file_extension == '.docx':
                return await self._load_docx(file_path)
            elif file_extension == '.txt':
                return await self._load_txt(file_path)
            elif file_extension == '.md':
                return await self._load_markdown(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_extension}")
                
        except Exception as e:
            logger.error(f"Error loading document {filename}: {str(e)}")
            raise
    
    async def _load_pdf(self, file_path: Path) -> List[Document]:
        """Load PDF document using LlamaIndex PDFReader."""
        reader = PDFReader()
        documents = reader.load_data(file_path)
        logger.info(f"Loaded {len(documents)} pages from PDF")
        return documents
    
    async def _load_docx(self, file_path: Path) -> List[Document]:
        """Load DOCX document using LlamaIndex DocxReader."""
        reader = DocxReader()
        documents = reader.load_data(file_path)
        logger.info(f"Loaded {len(documents)} sections from DOCX")
        return documents
    
    async def _load_txt(self, file_path: Path) -> List[Document]:
        """Load text document."""
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        document = Document(
            text=text, 
            metadata={"filename": file_path.name, "file_type": "txt"}
        )
        logger.info(f"Loaded text document: {len(text)} characters")
        return [document]
    
    async def _load_markdown(self, file_path: Path) -> List[Document]:
        """Load markdown document."""
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read()
        
        document = Document(
            text=text, 
            metadata={"filename": file_path.name, "file_type": "markdown"}
        )
        logger.info(f"Loaded markdown document: {len(text)} characters")
        return [document] 