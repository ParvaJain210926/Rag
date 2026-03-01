"""
Example usage of Kyvos RAG system
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from kyvos_rag import KyvosRAG
from kyvos_rag.kyvos_integration import KyvosDialogRAG, KyvosDocumentManager

async def basic_example():
    """Basic usage example"""
    print("=== Basic Kyvos RAG Example ===\n")
    
    # Create RAG system from environment
    rag = KyvosRAG.from_env()
    
    # Index a document
    pdf_path = "example_document.pdf"  # Replace with your PDF path
    if os.path.exists(pdf_path):
        result = await rag.index_document(pdf_path, "example_index.json")
        print(f"Indexed: {result['document_title']}")
        
        # Query the document
        questions = [
            "What are the main conclusions in this document?",
            "What methods were used in the analysis?",
            "What are the key findings?"
        ]
        
        for question in questions:
            result = await rag.query(question)
            print(f"\nQ: {question}")
            print(f"A: {result['answer']}")
            print(f"Sources: {len(result['retrieved_nodes'])} nodes")
    else:
        print(f"PDF file not found: {pdf_path}")

async def dialog_integration_example():
    """Dialog integration example"""
    print("\n=== Dialog Integration Example ===\n")
    
    # Create RAG system
    rag = KyvosRAG.from_env()
    
    # Create dialog integration
    dialog_rag = KyvosDialogRAG(rag)
    
    # Load previously indexed document
    try:
        rag.load_index("example_index.json")
        
        # Simulate dialog history
        dialog_history = [
            {"question": "What is this document about?", "answer": "This document discusses machine learning methods."},
            {"question": "What models are mentioned?", "answer": "The document mentions neural networks and decision trees."}
        ]
        
        # Process query with context
        query = "Which model performs better?"
        result = await dialog_rag.process_dialog_query(query, dialog_history)
        
        print(f"Original Query: {result['original_query']}")
        print(f"Answer: {result['answer']}")
        print(f"Context Used: {result['dialog_context_used']}")
        
        # Export in Kyvos format
        kyvos_format = dialog_rag.export_dialog_format(result)
        print(f"\nKyvos Format: {json.dumps(kyvos_format, indent=2)}")
        
    except FileNotFoundError:
        print("Index file not found. Run basic example first.")

async def document_management_example():
    """Document management example"""
    print("\n=== Document Management Example ===\n")
    
    # Create document manager
    doc_manager = KyvosDocumentManager()
    
    # Register documents
    doc_manager.register_document(
        "doc1", 
        "example_document.pdf",
        {"title": "Example Document", "category": "technical"}
    )
    
    # List documents
    print("Registered documents:")
    for doc in doc_manager.list_documents():
        print(f"- {doc['doc_id']}: {doc['metadata'].get('title', 'Untitled')}")

async def batch_processing_example():
    """Batch processing example"""
    print("\n=== Batch Processing Example ===\n")
    
    rag = KyvosRAG.from_env()
    dialog_rag = KyvosDialogRAG(rag)
    
    try:
        rag.load_index("example_index.json")
        
        # Multiple dialog sessions
        dialog_sessions = [
            {
                "session_id": "user1",
                "queries": [
                    "What is the main topic?",
                    "What are the key results?"
                ],
                "history": []
            },
            {
                "session_id": "user2", 
                "queries": [
                    "What methods were used?",
                    "What are the limitations?"
                ],
                "history": []
            }
        ]
        
        results = await dialog_rag.batch_process_dialogs(dialog_sessions)
        
        for session in results:
            print(f"\nSession {session['session_id']}:")
            for i, result in enumerate(session['results']):
                print(f"  Q{i+1}: {result['original_query']}")
                print(f"  A{i+1}: {result['answer'][:100]}...")
    
    except FileNotFoundError:
        print("Index file not found. Run basic example first.")

if __name__ == "__main__":
    import json
    
    # Run examples
    asyncio.run(basic_example())
    asyncio.run(dialog_integration_example())
    asyncio.run(document_management_example())
    asyncio.run(batch_processing_example())
