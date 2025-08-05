"""Pipeline orchestrator for coordinating document processing workflow."""

import asyncio
from pathlib import Path
from typing import Dict, Optional
from datetime import datetime

from loguru import logger

from backend.core.data_processing_pipeline.loader import DocumentLoader
from backend.core.data_processing_pipeline.processor import DocumentProcessor
from backend.core.data_processing_pipeline.simple_embeddings_indexer import (
    SimpleEmbeddingsIndexer
)
from backend.app.models import ProcessingStatus, PipelineStatus


class PipelineOrchestrator:
    """Orchestrates the complete document processing pipeline."""
    
    # Class-level storage for job status (shared across instances)
    _processing_jobs: Dict[str, PipelineStatus] = {}
    
    def __init__(self, upload_dir: str, weaviate_url: str, 
                 weaviate_api_key: str = None):
        self.upload_dir = upload_dir
        self.weaviate_url = weaviate_url
        self.weaviate_api_key = weaviate_api_key
        self.loader = DocumentLoader(upload_dir)
        self.processor = DocumentProcessor()
        self._indexer = None
    
    @property
    def indexer(self):
        """Lazy load the indexer."""
        if self._indexer is None:
            self._indexer = SimpleEmbeddingsIndexer(
                self.weaviate_url, self.weaviate_api_key
            )
        return self._indexer
    
    def _get_indexer_with_config(self, chunk_size: int, chunk_overlap: int):
        """Get indexer with specific chunk configuration."""
        return SimpleEmbeddingsIndexer(
            self.weaviate_url, self.weaviate_api_key,
            chunk_size=chunk_size, chunk_overlap=chunk_overlap
        )
    
    async def process_document(
        self, document_id: str, filename: str,
        chunk_size: int = 1024, chunk_overlap: int = 200
    ) -> PipelineStatus:
        """Process a document through the complete pipeline."""
        
        # Initialize job status
        job_status = PipelineStatus(
            document_id=document_id,
            status=ProcessingStatus.PROCESSING,
            progress=0.0,
            message="Starting document processing",
            started_at=datetime.utcnow()
        )
        
        self._processing_jobs[document_id] = job_status
        
        try:
            # Step 1: Parse, chunk, and index document using LlamaIndex
            logger.info(f"Starting LlamaIndex processing for {document_id}: {filename}")
            job_status.progress = 10.0
            job_status.message = "Parsing and chunking document with LlamaIndex..."
            await self._update_job_status(document_id, job_status)
            
            file_path = Path(self.upload_dir) / f"{document_id}_{filename}"
            logger.info(f"Processing document from: {file_path}")
            
            # Add intermediate progress updates for better UX
            job_status.progress = 25.0
            job_status.message = "Loading document content..."
            await self._update_job_status(document_id, job_status)
            await asyncio.sleep(1)
            
            job_status.progress = 40.0
            job_status.message = "Chunking document into segments..."
            await self._update_job_status(document_id, job_status)
            await asyncio.sleep(1)
            
            job_status.progress = 60.0
            job_status.message = "Processing document chunks..."
            await self._update_job_status(document_id, job_status)
            
            # Use LlamaIndex for complete pipeline: parse, chunk, and index
            configured_indexer = self._get_indexer_with_config(
                chunk_size, chunk_overlap
            )
            collection_name = await configured_indexer.process_and_index_file(
                str(file_path), 
                filename,
                collection_name=f"Document{document_id.replace('-', '_')}"
            )
            
            job_status.progress = 80.0
            job_status.message = "Document processed and indexed with LlamaIndex"
            logger.info(f"LlamaIndex processing completed: {collection_name}")
            await self._update_job_status(document_id, job_status)
            
            job_status.progress = 90.0
            job_status.message = "Finalizing indexing..."
            logger.info(f"LlamaIndex processing completed: {collection_name}")
            await self._update_job_status(document_id, job_status)
            
            # Step 4: Complete (100% progress)
            job_status.progress = 100.0
            job_status.status = ProcessingStatus.COMPLETED
            message = f"Successfully processed document with LlamaIndex in collection: {collection_name}"
            job_status.message = message
            job_status.completed_at = datetime.utcnow()
            
            # Get collection info for metadata
            collection_info = await configured_indexer.get_collection_info(
                collection_name
            )
            using_embeddings = collection_info.get("using_embeddings", False)
            indexing_method = ("LlamaIndex with Embeddings" 
                             if using_embeddings else "LlamaIndex Simple Storage")
            
            job_status.metadata = {
                "collection_name": collection_name,
                "total_chunks": collection_info.get("object_count", 0),
                "filename": filename,
                "indexing_method": indexing_method,
                "using_embeddings": using_embeddings,
                "processor": "LlamaIndex"
            }
            
            await self._update_job_status(document_id, job_status)
            
            logger.info(f"Successfully processed document {document_id}: {filename}")
            return job_status
            
        except Exception as e:
            # Handle errors
            job_status.status = ProcessingStatus.FAILED
            job_status.message = f"Processing failed: {str(e)}"
            job_status.completed_at = datetime.utcnow()
            job_status.error = str(e)
            
            await self._update_job_status(document_id, job_status)
            
            logger.error(f"Failed to process document {document_id}: {str(e)}")
            raise
    
    async def _update_job_status(self, document_id: str, status: PipelineStatus):
        """Update job status and log progress."""
        self._processing_jobs[document_id] = status
        logger.info(f"Document {document_id}: {status.message} ({status.progress:.1f}%)")
    
    def get_job_status(self, document_id: str) -> Optional[PipelineStatus]:
        """Get the current status of a processing job."""
        return self._processing_jobs.get(document_id)
    
    def get_all_jobs(self) -> Dict[str, PipelineStatus]:
        """Get all processing jobs."""
        return self._processing_jobs.copy()
    
    def cancel_job(self, document_id: str) -> bool:
        """Cancel a processing job."""
        if document_id in self._processing_jobs:
            job = self._processing_jobs[document_id]
            if job.status == ProcessingStatus.PROCESSING:
                job.status = ProcessingStatus.CANCELLED
                job.message = "Processing cancelled by user"
                job.completed_at = datetime.utcnow()
                return True
        return False 