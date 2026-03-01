"""
Kyvos-specific integrations for the RAG system
"""

import json
from typing import Dict, Any, List, Optional
from .core import KyvosRAG

class KyvosDialogRAG:
    """Integration layer for Kyvos Dialog system"""
    
    def __init__(self, kyvos_rag: KyvosRAG):
        self.rag = kyvos_rag
        self.dialog_context = []
    
    async def process_dialog_query(self, query: str, dialog_history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """Process query with dialog context"""
        # Enhance query with dialog context
        enhanced_query = self._enhance_query_with_context(query, dialog_history)
        
        # Get RAG results
        rag_result = await self.rag.query(enhanced_query)
        
        # Add dialog-specific metadata
        result = {
            **rag_result,
            "original_query": query,
            "enhanced_query": enhanced_query,
            "dialog_context_used": bool(dialog_history),
            "response_type": "dialog_rag"
        }
        
        return result
    
    def _enhance_query_with_context(self, query: str, dialog_history: Optional[List[Dict[str, str]]] = None) -> str:
        """Enhance query with dialog context"""
        if not dialog_history:
            return query
        
        # Get recent dialog context
        recent_context = dialog_history[-3:]  # Last 3 exchanges
        context_text = "\n".join([f"Q: {item.get('question', '')}\nA: {item.get('answer', '')}" for item in recent_context])
        
        enhanced_query = f"""
        Previous conversation context:
        {context_text}
        
        Current question: {query}
        
        Please answer the current question considering the conversation context.
        """
        
        return enhanced_query.strip()
    
    async def batch_process_dialogs(self, dialog_sessions: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process multiple dialog sessions"""
        results = []
        
        for session in dialog_sessions:
            session_id = session.get("session_id", "unknown")
            queries = session.get("queries", [])
            dialog_history = session.get("history", [])
            
            session_results = []
            for query in queries:
                result = await self.process_dialog_query(query, dialog_history)
                session_results.append(result)
                
                # Update dialog history
                dialog_history.append({
                    "question": query,
                    "answer": result.get("answer", "")
                })
            
            results.append({
                "session_id": session_id,
                "results": session_results,
                "total_queries": len(queries)
            })
        
        return results
    
    def export_dialog_format(self, rag_result: Dict[str, Any]) -> Dict[str, Any]:
        """Export RAG result in Kyvos dialog format"""
        return {
            "query": rag_result.get("original_query", ""),
            "answer": rag_result.get("answer", ""),
            "confidence": "high" if rag_result.get("num_retrieved", 0) > 0 else "low",
            "sources": [
                {
                    "title": node.get("title", ""),
                    "pages": node.get("page_range", ""),
                    "summary": node.get("summary", "")[:200] + "..." if node.get("summary") else ""
                }
                for node in rag_result.get("retrieved_nodes", [])
            ],
            "reasoning": rag_result.get("reasoning", ""),
            "metadata": {
                "retrieved_nodes": rag_result.get("num_retrieved", 0),
                "context_length": len(rag_result.get("context", "")),
                "response_type": rag_result.get("response_type", "rag")
            }
        }

class KyvosDocumentManager:
    """Document management for Kyvos system"""
    
    def __init__(self, base_path: str = "./kyvos_documents"):
        self.base_path = base_path
        self.document_registry = {}
    
    def register_document(self, doc_id: str, pdf_path: str, metadata: Optional[Dict[str, Any]] = None):
        """Register a document for Kyvos system"""
        self.document_registry[doc_id] = {
            "pdf_path": pdf_path,
            "metadata": metadata or {},
            "indexed": False,
            "index_path": f"{self.base_path}/{doc_id}_index.json"
        }
    
    async def index_document(self, doc_id: str, rag_system: KyvosRAG) -> Dict[str, Any]:
        """Index a registered document"""
        if doc_id not in self.document_registry:
            raise ValueError(f"Document {doc_id} not registered")
        
        doc_info = self.document_registry[doc_id]
        pdf_path = doc_info["pdf_path"]
        index_path = doc_info["index_path"]
        
        # Index the document
        result = await rag_system.index_document(pdf_path, index_path)
        
        # Mark as indexed
        self.document_registry[doc_id]["indexed"] = True
        self.document_registry[doc_id]["index_result"] = result
        
        return result
    
    def load_document_index(self, doc_id: str, rag_system: KyvosRAG) -> Dict[str, Any]:
        """Load a previously indexed document"""
        if doc_id not in self.document_registry:
            raise ValueError(f"Document {doc_id} not registered")
        
        doc_info = self.document_registry[doc_id]
        if not doc_info["indexed"]:
            raise ValueError(f"Document {doc_id} not indexed")
        
        index_path = doc_info["index_path"]
        return rag_system.load_index(index_path)
    
    def list_documents(self) -> List[Dict[str, Any]]:
        """List all registered documents"""
        return [
            {
                "doc_id": doc_id,
                "pdf_path": info["pdf_path"],
                "indexed": info["indexed"],
                "metadata": info["metadata"]
            }
            for doc_id, info in self.document_registry.items()
        ]
