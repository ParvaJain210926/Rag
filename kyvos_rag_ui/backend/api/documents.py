"""
API endpoints for document management
"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse
from typing import List, Optional
import asyncio

from ..models.schemas import DocumentInfo, DocumentUpload, DocumentStatus
from ..services.document_service import DocumentService
from ..services.rag_service import RAGService

router = APIRouter()

def get_document_service() -> DocumentService:
    """Get document service instance"""
    # This will be injected from app state in real implementation
    from ..main import document_service
    return document_service

def get_rag_service() -> RAGService:
    """Get RAG service instance"""
    # This will be injected from app state in real implementation
    from ..main import rag_service
    return rag_service

@router.post("/upload", response_model=DocumentInfo)
async def upload_document(
    file: UploadFile = File(...),
    title: Optional[str] = None,
    description: Optional[str] = None,
    doc_service: DocumentService = Depends(get_document_service),
    rag_service: RAGService = Depends(get_rag_service)
):
    """Upload and index a document"""
    
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Read file content
    try:
        content = await file.read()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading file: {str(e)}")
    
    # Create upload info
    upload_info = DocumentUpload(
        filename=file.filename,
        title=title,
        description=description
    )
    
    # Upload document
    try:
        doc_info = await doc_service.upload_document(content, upload_info)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading document: {str(e)}")
    
    # Start indexing in background
    asyncio.create_task(index_document_background(doc_info.id, doc_service, rag_service))
    
    return doc_info

async def index_document_background(doc_id: str, doc_service: DocumentService, rag_service: RAGService):
    """Background task to index document"""
    try:
        # Get document path
        pdf_path = doc_service.get_document_path(doc_id)
        if not pdf_path:
            raise Exception("Document file not found")
        
        # Index document
        result = await rag_service.index_document(doc_id, pdf_path)
        
        # Update document status
        doc_service.update_document_status(
            doc_id, 
            DocumentStatus.READY,
            page_count=result.get("total_pages", 0),
            node_count=len(result.get("node_mapping", {}))
        )
        
    except Exception as e:
        print(f"Error indexing document {doc_id}: {e}")
        doc_service.update_document_status(doc_id, DocumentStatus.ERROR)

@router.get("/", response_model=List[DocumentInfo])
async def list_documents(
    doc_service: DocumentService = Depends(get_document_service)
):
    """List all documents"""
    return doc_service.list_documents()

@router.get("/{doc_id}", response_model=DocumentInfo)
async def get_document(
    doc_id: str,
    doc_service: DocumentService = Depends(get_document_service)
):
    """Get document information"""
    doc = doc_service.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc

@router.delete("/{doc_id}")
async def delete_document(
    doc_id: str,
    doc_service: DocumentService = Depends(get_document_service)
):
    """Delete a document"""
    success = doc_service.delete_document(doc_id)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"message": "Document deleted successfully"}

@router.post("/{doc_id}/reindex")
async def reindex_document(
    doc_id: str,
    doc_service: DocumentService = Depends(get_document_service),
    rag_service: RAGService = Depends(get_rag_service)
):
    """Reindex a document"""
    doc = doc_service.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Update status to processing
    doc_service.update_document_status(doc_id, DocumentStatus.PROCESSING)
    
    # Start reindexing in background
    asyncio.create_task(index_document_background(doc_id, doc_service, rag_service))
    
    return {"message": "Document reindexing started"}

@router.get("/{doc_id}/download")
async def download_document(
    doc_id: str,
    doc_service: DocumentService = Depends(get_document_service)
):
    """Download original document file"""
    file_path = doc_service.get_document_path(doc_id)
    if not file_path:
        raise HTTPException(status_code=404, detail="Document file not found")
    
    from fastapi.responses import FileResponse
    doc = doc_service.get_document(doc_id)
    return FileResponse(
        file_path,
        media_type="application/pdf",
        filename=doc.filename
    )

@router.get("/stats/summary")
async def get_document_stats(
    doc_service: DocumentService = Depends(get_document_service)
):
    """Get document statistics"""
    return doc_service.get_document_stats()
