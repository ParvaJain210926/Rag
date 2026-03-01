"""
RAG service for backend operations
"""

import asyncio
import json
import uuid
from pathlib import Path
from typing import Dict, Any, List, Optional
import sys
import os

# Add the parent directory to Python path to import kyvos_rag
sys.path.append(str(Path(__file__).parent.parent.parent.parent / "kyvos_rag"))

try:
    from kyvos_rag import KyvosRAG
    from kyvos_rag.kyvos_integration import KyvosDialogRAG
    from kyvos_rag.config import KyvosRAGConfig, LLMConfig
except ImportError:
    print("Warning: kyvos_rag not found. Using mock implementation.")
    KyvosRAG = None

from ..models.config import Settings
from ..models.schemas import QueryRequest, QueryResponse, ChatRequest, ChatResponse

class RAGService:
    """Service for RAG operations"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.rag_systems: Dict[str, KyvosRAG] = {}
        self.dialog_systems: Dict[str, KyvosDialogRAG] = {}
        self._initialize_system()
    
    def _initialize_system(self):
        """Initialize the RAG system"""
        if KyvosRAG is None:
            print("Warning: KyvosRAG not available. Running in mock mode.")
            return
        
        try:
            # Create configuration
            llm_config = LLMConfig(
                api_key=self.settings.openai_api_key,
                model=self.settings.openai_model,
                temperature=self.settings.openai_temperature,
                max_tokens=self.settings.openai_max_tokens
            )
            
            config = KyvosRAGConfig(llm=llm_config)
            
            # Create global RAG system
            self.global_rag = KyvosRAG(config)
            self.global_dialog = KyvosDialogRAG(self.global_rag)
            
            print("✅ RAG system initialized successfully")
            
        except Exception as e:
            print(f"❌ Failed to initialize RAG system: {e}")
            self.global_rag = None
            self.global_dialog = None
    
    async def index_document(self, document_id: str, pdf_path: str) -> Dict[str, Any]:
        """Index a document"""
        if not self.global_rag:
            return self._mock_index_document(document_id, pdf_path)
        
        try:
            index_path = Path(self.settings.index_storage_path) / f"{document_id}.json"
            
            result = await self.global_rag.index_document(
                pdf_path, 
                str(index_path)
            )
            
            # Store document-specific RAG instance
            self.rag_systems[document_id] = self.global_rag
            self.dialog_systems[document_id] = self.global_dialog
            
            return result
            
        except Exception as e:
            print(f"Error indexing document {document_id}: {e}")
            raise
    
    async def load_document_index(self, document_id: str) -> bool:
        """Load a document index"""
        if not self.global_rag:
            return True  # Mock success
        
        try:
            index_path = Path(self.settings.index_storage_path) / f"{document_id}.json"
            
            if index_path.exists():
                self.global_rag.load_index(str(index_path))
                self.rag_systems[document_id] = self.global_rag
                self.dialog_systems[document_id] = self.global_dialog
                return True
            
            return False
            
        except Exception as e:
            print(f"Error loading index for document {document_id}: {e}")
            return False
    
    async def query_document(self, request: QueryRequest) -> QueryResponse:
        """Query a document"""
        if not self.global_rag:
            return self._mock_query(request)
        
        try:
            # Ensure document is loaded
            if request.document_id not in self.rag_systems:
                await self.load_document_index(request.document_id)
            
            # Perform query
            result = await self.global_rag.query(request.question)
            
            return QueryResponse(
                answer=result.get("answer", ""),
                reasoning=result.get("reasoning", ""),
                retrieved_nodes=result.get("retrieved_nodes", []),
                context_length=len(result.get("context", "")),
                processing_time=0.5  # Mock timing
            )
            
        except Exception as e:
            print(f"Error querying document {request.document_id}: {e}")
            raise
    
    async def chat_with_document(self, request: ChatRequest) -> ChatResponse:
        """Chat with a document using dialog context"""
        if not self.global_dialog:
            return self._mock_chat(request)
        
        try:
            # Ensure document is loaded
            if request.document_id not in self.dialog_systems:
                await self.load_document_index(request.document_id)
            
            # Process with dialog context
            dialog_history = []  # TODO: Load from session storage
            result = await self.global_dialog.process_dialog_query(
                request.message,
                dialog_history
            )
            
            # Convert to response format
            sources = [
                {
                    "title": node.get("title", ""),
                    "pages": node.get("page_range", ""),
                    "summary": node.get("summary", "")[:200] + "..." if node.get("summary") else ""
                }
                for node in result.get("retrieved_nodes", [])
            ]
            
            return ChatResponse(
                answer=result.get("answer", ""),
                reasoning=result.get("reasoning", ""),
                retrieved_nodes=result.get("retrieved_nodes", []),
                sources=sources,
                session_id=request.session_id or str(uuid.uuid4()),
                message_id=str(uuid.uuid4())
            )
            
        except Exception as e:
            print(f"Error in chat for document {request.document_id}: {e}")
            raise
    
    def get_document_tree(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Get document tree structure"""
        if not self.global_rag:
            return self._mock_tree(document_id)
        
        try:
            if document_id in self.rag_systems:
                doc_info = self.global_rag.get_document_info()
                tree = self.global_rag.tree_index.get_tree()
                
                return {
                    "document_id": document_id,
                    "document_title": doc_info.get("document_title", "Untitled"),
                    "total_pages": doc_info.get("total_pages", 0),
                    "total_nodes": doc_info.get("total_nodes", 0),
                    "tree": tree
                }
            
            return None
            
        except Exception as e:
            print(f"Error getting tree for document {document_id}: {e}")
            return None
    
    def _mock_index_document(self, document_id: str, pdf_path: str) -> Dict[str, Any]:
        """Mock document indexing"""
        return {
            "tree": [],
            "node_mapping": {},
            "total_pages": 10,
            "document_title": f"Mock Document {document_id}"
        }
    
    def _mock_query(self, request: QueryRequest) -> QueryResponse:
        """Mock query response"""
        return QueryResponse(
            answer=f"This is a mock answer to: {request.question}",
            reasoning="This is mock reasoning",
            retrieved_nodes=[],
            context_length=100,
            processing_time=0.1
        )
    
    def _mock_chat(self, request: ChatRequest) -> ChatResponse:
        """Mock chat response"""
        return ChatResponse(
            answer=f"This is a mock chat response to: {request.message}",
            reasoning="This is mock chat reasoning",
            retrieved_nodes=[],
            sources=[],
            session_id=request.session_id or "mock-session",
            message_id="mock-message"
        )
    
    def _mock_tree(self, document_id: str) -> Dict[str, Any]:
        """Mock tree structure"""
        return {
            "document_id": document_id,
            "document_title": f"Mock Document {document_id}",
            "total_pages": 10,
            "total_nodes": 5,
            "tree": [
                {
                    "node_id": "0001",
                    "title": "Introduction",
                    "level": 1,
                    "start_page": 1,
                    "end_page": 2,
                    "summary": "Mock introduction section"
                }
            ]
        }
