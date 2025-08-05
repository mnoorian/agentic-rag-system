import uuid
from fastapi import APIRouter, HTTPException, status

from backend.app.models import ChatMessage, ChatResponse

router = APIRouter()


@router.post("/send", response_model=ChatResponse)
async def send_message(message: ChatMessage):
    """Send a message to the AI assistant"""
    
    if not message.message.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty"
        )
    
    # Generate session ID if not provided
    session_id = message.session_id or f"session_{uuid.uuid4()}"
    
    # This would integrate with the actual AI system
    # For now, return a mock response
    response = ChatResponse(
        response=f"I received your message: '{message.message}'. "
                "This is a mock response. The actual AI system is not yet implemented.",
        sources=["mock_source_1", "mock_source_2"],
        session_id=session_id,
        metadata={
            "model": "mock_model",
            "response_time": 0.1
        }
    )
    
    return response


@router.get("/sessions/{session_id}/history")
async def get_chat_history(session_id: str):
    """Get chat history for a session"""
    # This would retrieve actual chat history
    # For now, return empty list
    return {
        "session_id": session_id,
        "messages": []
    }


@router.delete("/sessions/{session_id}")
async def clear_chat_history(session_id: str):
    """Clear chat history for a session"""
    # This would clear actual chat history
    # For now, return success
    return {"message": "Chat history cleared successfully"} 