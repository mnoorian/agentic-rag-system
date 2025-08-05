from fastapi import APIRouter, HTTPException, status
from typing import List

from backend.app.models import PipelineStatus, ProcessingStatus
from backend.core.data_processing_pipeline.orchestrator import PipelineOrchestrator
from backend.app.config import settings

router = APIRouter()


@router.post("/process/{document_id}")
async def start_processing(document_id: str):
    """Start processing a document through the pipeline"""
    try:
        orchestrator = PipelineOrchestrator(
            upload_dir=settings.upload_dir,
            weaviate_url=settings.weaviate_url,
            weaviate_api_key=settings.weaviate_api_key
        )
        
        # Get document filename from metadata (you might want to store this in a database)
        # For now, we'll need the filename to be passed or stored
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Use /upload endpoint to upload and process documents"
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start processing: {str(e)}"
        )


@router.get("/status/{document_id}", response_model=PipelineStatus)
async def get_processing_status(document_id: str):
    """Get the processing status of a document"""
    try:
        orchestrator = PipelineOrchestrator(
            upload_dir=settings.upload_dir,
            weaviate_url=settings.weaviate_url,
            weaviate_api_key=settings.weaviate_api_key
        )
        
        job_status = orchestrator.get_job_status(document_id)
        if job_status is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document processing job not found"
            )
        
        return job_status
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get processing status: {str(e)}"
        )


@router.get("/status", response_model=List[PipelineStatus])
async def list_processing_status():
    """List all processing statuses"""
    try:
        orchestrator = PipelineOrchestrator(
            upload_dir=settings.upload_dir,
            weaviate_url=settings.weaviate_url,
            weaviate_api_key=settings.weaviate_api_key
        )
        
        jobs = orchestrator.get_all_jobs()
        return list(jobs.values())
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list processing statuses: {str(e)}"
        )


@router.delete("/cancel/{document_id}")
async def cancel_processing(document_id: str):
    """Cancel document processing"""
    try:
        orchestrator = PipelineOrchestrator(
            upload_dir=settings.upload_dir,
            weaviate_url=settings.weaviate_url,
            weaviate_api_key=settings.weaviate_api_key
        )
        
        cancelled = orchestrator.cancel_job(document_id)
        if not cancelled:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Document processing job not found or cannot be cancelled"
            )
        
        return {"message": "Processing cancelled successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to cancel processing: {str(e)}"
        ) 