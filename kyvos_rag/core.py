"""
Core Kyvos RAG system - Main interface
"""

import os
import json
from typing import List, Dict, Any, Optional
from .config import KyvosRAGConfig, LLMConfig, IndexingConfig, RetrievalConfig
from .llm_client import LLMClient
from .tree_index import TreeIndex
from .retriever import ReasoningRetriever

class KyvosRAG:
    """Main Kyvos RAG system for reasoning-based document retrieval"""
    
    def __init__(self, config: KyvosRAGConfig):
        self.config = config
        self.llm_client = LLMClient(config.llm)
        self.tree_index = TreeIndex(self.llm_client, config.indexing)
        self.retriever = ReasoningRetriever(self.llm_client, config.retrieval)
        self._current_document = None
    
    @classmethod
    def from_env(cls, api_key_env: str = "OPENAI_API_KEY"):
        """Create KyvosRAG from environment variables"""
        config = KyvosRAGConfig.from_env(api_key_env)
        return cls(config)
    
    async def index_document(self, pdf_path: str, save_path: Optional[str] = None) -> Dict[str, Any]:
        """Index a PDF document for retrieval"""
        print(f"Indexing document: {pdf_path}")
        
        # Build tree index
        result = await self.tree_index.index_document(pdf_path)
        
        # Save index if path provided
        if save_path:
            self.tree_index.save_tree(save_path)
            print(f"Index saved to: {save_path}")
        
        self._current_document = result
        print(f"Document indexed successfully: {result['document_title']}")
        print(f"Total pages: {result['total_pages']}")
        print(f"Tree nodes: {len(result['node_mapping'])}")
        
        return result
    
    def load_index(self, index_path: str) -> Dict[str, Any]:
        """Load previously saved index"""
        self.tree_index.load_tree(index_path)
        tree = self.tree_index.get_tree()
        node_mapping = self.tree_index.get_all_nodes()
        
        self._current_document = {
            "tree": tree,
            "node_mapping": node_mapping,
            "loaded_from": index_path
        }
        
        print(f"Index loaded from: {index_path}")
        print(f"Loaded {len(node_mapping)} nodes")
        
        return self._current_document
    
    async def query(self, question: str) -> Dict[str, Any]:
        """Query the indexed document"""
        if not self._current_document:
            raise ValueError("No document indexed. Call index_document() or load_index() first.")
        
        print(f"Querying: {question}")
        
        tree = self._current_document["tree"]
        node_mapping = self._current_document["node_mapping"]
        
        # Perform reasoning-based retrieval
        result = await self.retriever.retrieve(question, tree, node_mapping)
        
        print(f"Retrieved {result['num_retrieved']} nodes")
        print(f"Answer generated")
        
        return result
    
    async def batch_query(self, questions: List[str]) -> List[Dict[str, Any]]:
        """Query multiple questions"""
        if not self._current_document:
            raise ValueError("No document indexed. Call index_document() or load_index() first.")
        
        tree = self._current_document["tree"]
        node_mapping = self._current_document["node_mapping"]
        
        return await self.retriever.batch_retrieve(questions, tree, node_mapping)
    
    def get_document_info(self) -> Dict[str, Any]:
        """Get information about current document"""
        if not self._current_document:
            return {"status": "No document loaded"}
        
        tree = self._current_document["tree"]
        node_mapping = self._current_document["node_mapping"]
        
        return {
            "document_title": self._current_document.get("document_title", "Unknown"),
            "total_pages": self._current_document.get("total_pages", 0),
            "total_nodes": len(node_mapping),
            "tree_summary": self.retriever.get_tree_summary(tree),
            "root_sections": [node.get("title", "Untitled") for node in tree]
        }
    
    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        """Get specific node by ID"""
        if not self._current_document:
            return None
        
        node_mapping = self._current_document["node_mapping"]
        return self.retriever.get_node_by_id(node_id, node_mapping)
    
    def print_tree(self):
        """Print tree structure"""
        if not self._current_document:
            print("No document loaded")
            return
        
        from .utils import print_tree
        tree = self._current_document["tree"]
        print_tree(tree)
    
    def export_results(self, results: Dict[str, Any], output_path: str):
        """Export query results to file"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        print(f"Results exported to: {output_path}")
