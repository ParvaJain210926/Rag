"""
API endpoints for chat functionality
"""

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse
from typing import List, Dict, Any
import json
import asyncio
from datetime import datetime

from ..models.schemas import ChatRequest, ChatResponse, ChatMessage
from ..services.rag_service import RAGService

router = APIRouter()

# Store active chat sessions
chat_sessions: Dict[str, List[ChatMessage]] = {}

def get_rag_service() -> RAGService:
    """Get RAG service instance"""
    from ..main import rag_service
    return rag_service

@router.post("/", response_model=ChatResponse)
async def chat_with_document(
    request: ChatRequest,
    rag_service: RAGService = Depends(get_rag_service)
):
    """Send a chat message and get response"""
    
    try:
        # Process chat request
        response = await rag_service.chat_with_document(request)
        
        # Store in session
        if request.session_id:
            if request.session_id not in chat_sessions:
                chat_sessions[request.session_id] = []
            
            # Add user message
            user_message = ChatMessage(
                role="user",
                content=request.message,
                node_ids=response.retrieved_nodes[0].get("node_id") if response.retrieved_nodes else None
            )
            chat_sessions[request.session_id].append(user_message)
            
            # Add assistant message
            assistant_message = ChatMessage(
                role="assistant",
                content=response.answer,
                reasoning=response.reasoning,
                node_ids=[node.get("node_id") for node in response.retrieved_nodes]
            )
            chat_sessions[request.session_id].append(assistant_message)
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat request: {str(e)}")

@router.get("/{session_id}/history")
async def get_chat_history(session_id: str):
    """Get chat history for a session"""
    if session_id not in chat_sessions:
        return {"messages": [], "session_id": session_id}
    
    return {
        "session_id": session_id,
        "messages": [msg.model_dump() for msg in chat_sessions[session_id]]
    }

@router.delete("/{session_id}/history")
async def clear_chat_history(session_id: str):
    """Clear chat history for a session"""
    if session_id in chat_sessions:
        chat_sessions[session_id] = []
    
    return {"message": "Chat history cleared"}

@router.get("/sessions")
async def list_chat_sessions():
    """List all active chat sessions"""
    sessions = []
    for session_id, messages in chat_sessions.items():
        if messages:
            sessions.append({
                "session_id": session_id,
                "message_count": len(messages),
                "last_activity": messages[-1].timestamp,
                "document_id": messages[0].metadata.get("document_id") if messages else None
            })
    
    return {"sessions": sessions}

@router.websocket("/ws/{session_id}")
async def websocket_chat(
    websocket: WebSocket,
    session_id: str,
    rag_service: RAGService = Depends(get_rag_service)
):
    """WebSocket endpoint for real-time chat"""
    await websocket.accept()
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Create chat request
            chat_request = ChatRequest(
                message=message_data.get("message", ""),
                session_id=session_id,
                document_id=message_data.get("document_id", "")
            )
            
            # Process request
            response = await rag_service.chat_with_document(chat_request)
            
            # Store in session
            if session_id not in chat_sessions:
                chat_sessions[session_id] = []
            
            # Add messages to session
            user_message = ChatMessage(
                role="user",
                content=chat_request.message,
                timestamp=datetime.now()
            )
            chat_sessions[session_id].append(user_message)
            
            assistant_message = ChatMessage(
                role="assistant",
                content=response.answer,
                reasoning=response.reasoning,
                timestamp=datetime.now()
            )
            chat_sessions[session_id].append(assistant_message)
            
            # Send response
            response_data = {
                "type": "response",
                "answer": response.answer,
                "reasoning": response.reasoning,
                "sources": response.sources,
                "retrieved_nodes": response.retrieved_nodes,
                "timestamp": datetime.now().isoformat()
            }
            
            await websocket.send_text(json.dumps(response_data))
            
    except WebSocketDisconnect:
        # Client disconnected
        pass
    except Exception as e:
        # Send error message
        error_data = {
            "type": "error",
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        }
        await websocket.send_text(json.dumps(error_data))

@router.post("/batch")
async def batch_chat(
    requests: List[ChatRequest],
    rag_service: RAGService = Depends(get_rag_service)
):
    """Process multiple chat requests"""
    responses = []
    
    for request in requests:
        try:
            response = await rag_service.chat_with_document(request)
            responses.append(response)
        except Exception as e:
            responses.append({
                "error": str(e),
                "session_id": request.session_id,
                "message": request.message
            })
    
    return {"responses": responses}
