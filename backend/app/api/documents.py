import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import (
    APIRouter, UploadFile, File, HTTPException, status, 
    BackgroundTasks, Query, Form
)

from backend.app.config import settings
from backend.app.models import (
    DocumentResponse, ProcessingStatus, DocumentListResponse
)
from backend.core.data_processing_pipeline.orchestrator import PipelineOrchestrator

router = APIRouter()

# Simple in-memory document storage (in production, use a proper database)
_documents_db = {}


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    chunk_size: int = Form(1024),
    chunk_overlap: int = Form(200),
    background_tasks: BackgroundTasks = None
):
    """Upload a document for processing"""
    
    # Validate file type
    allowed_extensions = {".pdf", ".txt", ".docx", ".md"}
    file_extension = Path(file.filename).suffix.lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type {file_extension} not supported. "
                   f"Allowed: {', '.join(allowed_extensions)}"
        )
    
    # Validate file size (10MB limit)
    max_size = 10 * 1024 * 1024  # 10MB
    if file.size and file.size > max_size:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File size exceeds 10MB limit"
        )
    
    # Generate unique document ID
    document_id = str(uuid.uuid4())
    
    # Create upload directory
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    # Save file
    file_path = upload_dir / f"{document_id}_{file.filename}"
    try:
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {str(e)}"
        )
    
    # Create document record
    document = DocumentResponse(
        id=document_id,
        filename=file.filename,
        status=ProcessingStatus.PENDING,
        uploaded_at=datetime.utcnow(),
        file_size=len(content),
        metadata={
            "file_path": str(file_path),
            "content_type": file.content_type,
            "file_extension": file_extension
        }
    )
    
    # Store document in memory
    _documents_db[document_id] = document
    
    # Start background processing if background_tasks is available
    if background_tasks:
        background_tasks.add_task(
            process_document_background, document_id, file.filename, chunk_size, chunk_overlap
        )
        document.status = ProcessingStatus.PROCESSING
    
    return document


async def process_document_background(document_id: str, filename: str, 
                                   chunk_size: int = 1024, chunk_overlap: int = 200):
    """Background task to process uploaded document."""
    try:
        orchestrator = PipelineOrchestrator(
            upload_dir=settings.upload_dir,
            weaviate_url=settings.weaviate_url,
            weaviate_api_key=settings.weaviate_api_key
        )
        
        result = await orchestrator.process_document(document_id, filename, chunk_size, chunk_overlap)
        
        # Update document record with processing results
        if document_id in _documents_db:
            doc = _documents_db[document_id]
            doc.status = result.status
            doc.processed_at = result.completed_at
            if result.metadata:
                doc.chunks_count = result.metadata.get("total_chunks")
                doc.collection_name = result.metadata.get("collection_name")
                doc.indexing_method = result.metadata.get("indexing_method")
                doc.metadata.update(result.metadata)
        
    except Exception as e:
        # Update document status to failed
        if document_id in _documents_db:
            _documents_db[document_id].status = ProcessingStatus.FAILED
            _documents_db[document_id].metadata["error"] = str(e)
        
        # Log error but don't raise to avoid breaking background task
        from loguru import logger
        logger.error(f"Background processing failed for {document_id}: {str(e)}")


@router.get("/", response_model=DocumentListResponse)
async def list_documents(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Page size"),
    status_filter: Optional[ProcessingStatus] = Query(None, description="Filter by status")
):
    """List all uploaded documents with pagination"""
    
    # Filter documents by status if specified
    documents = list(_documents_db.values())
    if status_filter:
        documents = [doc for doc in documents if doc.status == status_filter]
    
    # Sort by upload date (newest first)
    documents.sort(key=lambda x: x.uploaded_at, reverse=True)
    
    # Calculate pagination
    total_count = len(documents)
    total_pages = (total_count + page_size - 1) // page_size
    start_idx = (page - 1) * page_size
    end_idx = start_idx + page_size
    
    # Get page of documents
    page_documents = documents[start_idx:end_idx]
    
    return DocumentListResponse(
        documents=page_documents,
        total_count=total_count,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(document_id: str):
    """Get document details by ID"""
    if document_id not in _documents_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    return _documents_db[document_id]


@router.delete("/{document_id}")
async def delete_document(document_id: str):
    """Delete a document"""
    if document_id not in _documents_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Get document info
    document = _documents_db[document_id]
    
    # Delete file from disk
    try:
        file_path = document.metadata.get("file_path")
        if file_path and Path(file_path).exists():
            Path(file_path).unlink()
    except Exception as e:
        from loguru import logger
        logger.warning(f"Failed to delete file {file_path}: {str(e)}")
    
    # Remove from memory
    del _documents_db[document_id]
    
    return {"message": "Document deleted successfully"}


@router.get("/stats/summary")
async def get_document_stats():
    """Get document processing statistics"""
    documents = list(_documents_db.values())
    
    total_documents = len(documents)
    status_counts = {}
    total_size = 0
    total_chunks = 0
    
    for doc in documents:
        status_counts[doc.status] = status_counts.get(doc.status, 0) + 1
        total_size += doc.file_size
        if doc.chunks_count:
            total_chunks += doc.chunks_count
    
    return {
        "total_documents": total_documents,
        "status_distribution": status_counts,
        "total_size_bytes": total_size,
        "total_size_mb": round(total_size / (1024 * 1024), 2),
        "total_chunks": total_chunks,
        "average_chunks_per_document": (
            round(total_chunks / total_documents, 2) 
            if total_documents > 0 else 0
        )
    } 