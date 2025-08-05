from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class ProcessingStatus(str, Enum):
    """Document processing status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class DocumentUpload(BaseModel):
    """Document upload request model"""
    filename: str = Field(..., description="Name of the uploaded file")
    content_type: str = Field(..., description="MIME type of the file")
    size: int = Field(..., description="File size in bytes")


class DocumentResponse(BaseModel):
    """Document response model"""
    id: str = Field(..., description="Unique document identifier")
    filename: str = Field(..., description="Original filename")
    status: ProcessingStatus = Field(..., description="Processing status")
    uploaded_at: datetime = Field(..., description="Upload timestamp")
    processed_at: Optional[datetime] = Field(
        None, description="Processing completion timestamp"
    )
    file_size: int = Field(..., description="File size in bytes")
    chunks_count: Optional[int] = Field(
        None, description="Number of chunks created"
    )
    collection_name: Optional[str] = Field(
        None, description="Weaviate collection name"
    )
    indexing_method: Optional[str] = Field(
        None, description="Indexing method used"
    )
    metadata: Optional[Dict[str, Any]] = Field(
        None, description="Document metadata"
    )


class PipelineStatus(BaseModel):
    """Pipeline processing status model"""
    document_id: str = Field(..., description="Document identifier")
    status: ProcessingStatus = Field(..., description="Processing status")
    progress: float = Field(
        ..., ge=0, le=100, description="Processing progress percentage"
    )
    message: str = Field(..., description="Status message")
    started_at: Optional[datetime] = Field(
        None, description="Processing start timestamp"
    )
    completed_at: Optional[datetime] = Field(
        None, description="Processing completion timestamp"
    )
    error: Optional[str] = Field(None, description="Error message if failed")
    metadata: Optional[Dict[str, Any]] = Field(
        None, description="Processing metadata"
    )


class ChatMessage(BaseModel):
    """Chat message request model"""
    message: str = Field(..., min_length=1, description="User message")
    session_id: Optional[str] = Field(None, description="Chat session identifier")


class ChatResponse(BaseModel):
    """Chat response model"""
    response: str = Field(..., description="AI response")
    sources: List[str] = Field(default_factory=list, description="Source documents")
    session_id: str = Field(..., description="Chat session identifier")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Response metadata")


class HealthCheck(BaseModel):
    """Health check response model"""
    status: str = Field(..., description="Service status")
    timestamp: datetime = Field(..., description="Check timestamp")
    services: Dict[str, str] = Field(..., description="Dependent services status")


class CollectionInfo(BaseModel):
    """Weaviate collection information model"""
    name: str = Field(..., description="Collection name")
    object_count: int = Field(
        ..., description="Number of objects in collection"
    )
    properties: int = Field(..., description="Number of properties")
    vectorizer: str = Field(..., description="Vectorizer type")
    vector_index_type: str = Field(..., description="Vector index type")
    created_at: Optional[datetime] = Field(
        None, description="Collection creation timestamp"
    )
    last_updated: Optional[datetime] = Field(
        None, description="Last update timestamp"
    )


class DatabaseStatus(BaseModel):
    """Database status model"""
    status: str = Field(..., description="Database health status")
    version: str = Field(..., description="Weaviate version")
    hostname: str = Field(..., description="Hostname")
    total_collections: int = Field(
        ..., description="Total number of collections"
    )
    total_objects: int = Field(..., description="Total number of objects")
    collections: List[CollectionInfo] = Field(
        default_factory=list, description="Collection details"
    )
    modules: Dict[str, Any] = Field(
        default_factory=dict, description="Installed modules"
    )
    timestamp: datetime = Field(..., description="Status check timestamp")


class DocumentListResponse(BaseModel):
    """Document list response model"""
    documents: List[DocumentResponse] = Field(..., description="List of documents")
    total_count: int = Field(..., description="Total number of documents")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Page size")
    total_pages: int = Field(..., description="Total number of pages") 