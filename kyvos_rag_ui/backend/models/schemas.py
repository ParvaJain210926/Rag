"""
Pydantic schemas for API models
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class DocumentStatus(str, Enum):
    PROCESSING = "processing"
    READY = "ready"
    ERROR = "error"

class ChatMessage(BaseModel):
    """Chat message model"""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    node_ids: Optional[List[str]] = None
    reasoning: Optional[str] = None

class ChatSession(BaseModel):
    """Chat session model"""
    session_id: str
    document_id: str
    messages: List[ChatMessage] = []
    created_at: datetime = Field(default_factory=datetime.now)
    last_activity: datetime = Field(default_factory=datetime.now)

class DocumentUpload(BaseModel):
    """Document upload request"""
    filename: str
    title: Optional[str] = None
    description: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = {}

class DocumentInfo(BaseModel):
    """Document information"""
    id: str
    filename: str
    title: str
    description: Optional[str] = None
    status: DocumentStatus
    file_size: int
    page_count: Optional[int] = None
    node_count: Optional[int] = None
    created_at: datetime
    indexed_at: Optional[datetime] = None
    metadata: Dict[str, Any] = {}

class TreeNode(BaseModel):
    """Tree node model"""
    node_id: str
    title: str
    level: int
    start_page: int
    end_page: int
    summary: Optional[str] = None
    text: Optional[str] = None
    nodes: Optional[List['TreeNode']] = []

class TreeStructure(BaseModel):
    """Complete tree structure"""
    document_id: str
    document_title: str
    total_pages: int
    total_nodes: int
    tree: List[TreeNode]

class ChatRequest(BaseModel):
    """Chat request model"""
    message: str
    session_id: Optional[str] = None
    document_id: str
    context_nodes: Optional[List[str]] = None

class ChatResponse(BaseModel):
    """Chat response model"""
    answer: str
    reasoning: str
    retrieved_nodes: List[Dict[str, Any]]
    sources: List[Dict[str, str]]
    session_id: str
    message_id: str

class QueryRequest(BaseModel):
    """Query request model"""
    question: str
    document_id: str
    max_nodes: Optional[int] = 5

class QueryResponse(BaseModel):
    """Query response model"""
    answer: str
    reasoning: str
    retrieved_nodes: List[Dict[str, Any]]
    context_length: int
    processing_time: float

class AnalyticsEvent(BaseModel):
    """Analytics event model"""
    event_type: str
    document_id: Optional[str] = None
    session_id: Optional[str] = None
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.now)

class DocumentStats(BaseModel):
    """Document statistics"""
    total_documents: int
    total_pages: int
    total_nodes: int
    processing_documents: int
    error_documents: int

class ChatStats(BaseModel):
    """Chat statistics"""
    total_sessions: int
    total_messages: int
    average_session_length: float
    most_active_documents: List[Dict[str, Any]]

class SystemInfo(BaseModel):
    """System information"""
    status: str
    version: str
    features: List[str]
    document_stats: DocumentStats
    chat_stats: ChatStats
