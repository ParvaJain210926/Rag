"""
Document management service
"""

import os
import uuid
import aiofiles
import asyncio
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from ..models.config import Settings
from ..models.schemas import DocumentInfo, DocumentStatus, DocumentUpload

class DocumentService:
    """Service for document management"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.documents: Dict[str, DocumentInfo] = {}
        self._load_existing_documents()
    
    def _load_existing_documents(self):
        """Load existing documents from storage"""
        docs_path = Path(self.settings.document_storage_path)
        if not docs_path.exists():
            return
        
        # Load document registry
        registry_path = docs_path / "registry.json"
        if registry_path.exists():
            try:
                with open(registry_path, 'r') as f:
                    data = json.load(f)
                    for doc_id, doc_data in data.items():
                        self.documents[doc_id] = DocumentInfo(**doc_data)
            except Exception as e:
                print(f"Error loading document registry: {e}")
    
    def _save_registry(self):
        """Save document registry"""
        docs_path = Path(self.settings.document_storage_path)
        registry_path = docs_path / "registry.json"
        
        try:
            data = {}
            for doc_id, doc_info in self.documents.items():
                data[doc_id] = doc_info.model_dump()
            
            with open(registry_path, 'w') as f:
                json.dump(data, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving document registry: {e}")
    
    async def upload_document(self, file_content: bytes, upload_info: DocumentUpload) -> DocumentInfo:
        """Upload and register a document"""
        # Generate document ID
        doc_id = str(uuid.uuid4())
        
        # Validate file size
        if len(file_content) > self.settings.max_file_size:
            raise ValueError(f"File size exceeds maximum allowed size of {self.settings.max_file_size} bytes")
        
        # Save file
        docs_path = Path(self.settings.document_storage_path)
        file_path = docs_path / f"{doc_id}.pdf"
        
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(file_content)
        
        # Create document info
        doc_info = DocumentInfo(
            id=doc_id,
            filename=upload_info.filename,
            title=upload_info.title or upload_info.filename,
            description=upload_info.description,
            status=DocumentStatus.PROCESSING,
            file_size=len(file_content),
            created_at=datetime.now(),
            metadata=upload_info.metadata or {}
        )
        
        # Register document
        self.documents[doc_id] = doc_info
        self._save_registry()
        
        return doc_info
    
    def get_document(self, doc_id: str) -> Optional[DocumentInfo]:
        """Get document information"""
        return self.documents.get(doc_id)
    
    def list_documents(self) -> List[DocumentInfo]:
        """List all documents"""
        return list(self.documents.values())
    
    def update_document_status(self, doc_id: str, status: DocumentStatus, **kwargs):
        """Update document status"""
        if doc_id in self.documents:
            doc = self.documents[doc_id]
            doc.status = status
            
            if status == DocumentStatus.READY:
                doc.indexed_at = datetime.now()
                if 'page_count' in kwargs:
                    doc.page_count = kwargs['page_count']
                if 'node_count' in kwargs:
                    doc.node_count = kwargs['node_count']
            
            self._save_registry()
    
    def delete_document(self, doc_id: str) -> bool:
        """Delete a document"""
        if doc_id not in self.documents:
            return False
        
        # Remove file
        docs_path = Path(self.settings.document_storage_path)
        file_path = docs_path / f"{doc_id}.pdf"
        if file_path.exists():
            file_path.unlink()
        
        # Remove index
        index_path = Path(self.settings.index_storage_path) / f"{doc_id}.json"
        if index_path.exists():
            index_path.unlink()
        
        # Remove from registry
        del self.documents[doc_id]
        self._save_registry()
        
        return True
    
    def get_document_path(self, doc_id: str) -> Optional[str]:
        """Get file path for document"""
        docs_path = Path(self.settings.document_storage_path)
        file_path = docs_path / f"{doc_id}.pdf"
        return str(file_path) if file_path.exists() else None
    
    def get_document_stats(self) -> Dict[str, Any]:
        """Get document statistics"""
        total = len(self.documents)
        processing = sum(1 for doc in self.documents.values() if doc.status == DocumentStatus.PROCESSING)
        ready = sum(1 for doc in self.documents.values() if doc.status == DocumentStatus.READY)
        error = sum(1 for doc in self.documents.values() if doc.status == DocumentStatus.ERROR)
        
        total_pages = sum(doc.page_count or 0 for doc in self.documents.values())
        total_nodes = sum(doc.node_count or 0 for doc in self.documents.values())
        total_size = sum(doc.file_size for doc in self.documents.values())
        
        return {
            "total_documents": total,
            "processing_documents": processing,
            "ready_documents": ready,
            "error_documents": error,
            "total_pages": total_pages,
            "total_nodes": total_nodes,
            "total_size": total_size
        }
