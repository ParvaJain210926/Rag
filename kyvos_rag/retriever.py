"""
Reasoning-based retriever for Kyvos RAG system
"""

import json
from typing import List, Dict, Any, Optional, Tuple
from .llm_client import LLMClient
from .config import RetrievalConfig
from .utils import remove_fields

class ReasoningRetriever:
    """Reasoning-based document retriever"""
    
    def __init__(self, llm_client: LLMClient, config: RetrievalConfig):
        self.llm_client = llm_client
        self.config = config
    
    async def retrieve(self, query: str, tree: List[Dict[str, Any]], node_mapping: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Retrieve relevant nodes using reasoning-based search"""
        
        # Step 1: Tree search to find relevant nodes
        search_result = await self._search_tree(query, tree)
        
        # Step 2: Extract content from relevant nodes
        retrieved_nodes = []
        context_parts = []
        
        for node_id in search_result.get("node_list", []):
            node = node_mapping.get(node_id)
            if node:
                retrieved_nodes.append({
                    "node_id": node_id,
                    "title": node.get("title", ""),
                    "summary": node.get("summary", ""),
                    "text": node.get("text", ""),
                    "page_range": f"{node.get('start_page', '?')}-{node.get('end_page', '?')}"
                })
                context_parts.append(node.get("text", ""))
        
        # Step 3: Generate answer
        context = "\n\n".join(context_parts)
        answer = await self.llm_client.generate_answer(query, context)
        
        return {
            "query": query,
            "reasoning": search_result.get("thinking", ""),
            "retrieved_nodes": retrieved_nodes,
            "context": context,
            "answer": answer,
            "num_retrieved": len(retrieved_nodes)
        }
    
    async def _search_tree(self, query: str, tree: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Search tree for relevant nodes using LLM reasoning"""
        # Remove text to reduce context size
        tree_without_text = remove_fields(tree, fields=['text'])
        
        # Convert to string for LLM
        tree_str = json.dumps(tree_without_text, indent=2)
        
        # Use LLM to search
        result = await self.llm_client.search_tree(query, tree_str)
        
        # Limit number of nodes
        node_list = result.get("node_list", [])
        if len(node_list) > self.config.max_nodes_to_retrieve:
            node_list = node_list[:self.config.max_nodes_to_retrieve]
        
        return {
            "thinking": result.get("thinking", ""),
            "node_list": node_list
        }
    
    async def batch_retrieve(self, queries: List[str], tree: List[Dict[str, Any]], node_mapping: Dict[str, Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Retrieve for multiple queries"""
        results = []
        for query in queries:
            result = await self.retrieve(query, tree, node_mapping)
            results.append(result)
        return results
    
    def get_node_by_id(self, node_id: str, node_mapping: Dict[str, Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Get specific node by ID"""
        return node_mapping.get(node_id)
    
    def get_tree_summary(self, tree: List[Dict[str, Any]]) -> str:
        """Get summary of tree structure"""
        def count_nodes(nodes):
            count = 0
            for node in nodes:
                count += 1
                if 'nodes' in node:
                    count += count_nodes(node['nodes'])
            return count
        
        total_nodes = count_nodes(tree)
        root_titles = [node.get('title', 'Untitled') for node in tree]
        
        return f"Tree contains {total_nodes} nodes with main sections: {', '.join(root_titles)}"
