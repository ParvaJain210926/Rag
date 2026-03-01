"""
Tree indexing for Kyvos RAG system
"""

import json
import uuid
from typing import List, Dict, Any, Optional, Tuple
from .utils import extract_text_from_pdf, clean_text, count_tokens
from .llm_client import LLMClient
from .config import IndexingConfig

class TreeIndex:
    """Hierarchical tree index for documents"""
    
    def __init__(self, llm_client: LLMClient, config: IndexingConfig):
        self.llm_client = llm_client
        self.config = config
        self.tree = []
        self.node_mapping = {}
    
    async def index_document(self, pdf_path: str) -> Dict[str, Any]:
        """Index a PDF document into tree structure"""
        # Extract text from PDF
        pages = extract_text_from_pdf(pdf_path)
        
        # Extract document structure
        full_text = "\n".join([page[0] for page in pages])
        structure = await self.llm_client.extract_structure(full_text)
        
        # Build tree structure
        tree = await self._build_tree(structure, pages)
        
        # Create node mapping
        self.node_mapping = self._create_mapping(tree)
        self.tree = tree
        
        return {
            "tree": tree,
            "node_mapping": self.node_mapping,
            "total_pages": len(pages),
            "document_title": structure.get("title", "Untitled Document")
        }
    
    async def _build_tree(self, structure: Dict[str, Any], pages: List[Tuple[str, int]]) -> List[Dict[str, Any]]:
        """Build hierarchical tree from structure and pages"""
        sections = structure.get("sections", [])
        tree = []
        
        for i, section in enumerate(sections):
            node = await self._create_node(section, pages, str(i).zfill(4))
            tree.append(node)
        
        return tree
    
    async def _create_node(self, section: Dict[str, Any], pages: List[Tuple[str, int]], node_id: str) -> Dict[str, Any]:
        """Create a tree node from section"""
        node = {
            "node_id": node_id,
            "title": section.get("title", "Untitled"),
            "level": section.get("level", 1),
            "start_page": section.get("start_page", 1),
            "end_page": section.get("end_page", len(pages)),
        }
        
        # Extract text for this section
        start_idx = max(0, node["start_page"] - 1)
        end_idx = min(len(pages), node["end_page"])
        section_text = "\n".join([pages[i][0] for i in range(start_idx, end_idx)])
        
        # Clean and truncate text if needed
        section_text = clean_text(section_text)
        if count_tokens(section_text) > self.config.max_tokens_per_node:
            section_text = section_text[:self.config.max_tokens_per_node * 4]  # Rough truncation
        
        node["text"] = section_text
        
        # Generate summary if enabled
        if self.config.include_summaries:
            node["summary"] = await self.llm_client.generate_summary(section_text)
        
        # Handle subsections
        subsections = section.get("subsections", [])
        if subsections:
            node["nodes"] = []
            for i, subsection in enumerate(subsections):
                child_node_id = f"{node_id}{str(i).zfill(2)}"
                child_node = await self._create_node(subsection, pages, child_node_id)
                node["nodes"].append(child_node)
        
        return node
    
    def _create_mapping(self, tree: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
        """Create node mapping from tree"""
        mapping = {}
        
        def traverse(nodes):
            for node in nodes:
                if "node_id" in node:
                    mapping[node["node_id"]] = node
                if "nodes" in node:
                    traverse(node["nodes"])
        
        traverse(tree)
        return mapping
    
    def get_tree(self) -> List[Dict[str, Any]]:
        """Get the tree structure"""
        return self.tree
    
    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific node by ID"""
        return self.node_mapping.get(node_id)
    
    def get_all_nodes(self) -> Dict[str, Dict[str, Any]]:
        """Get all nodes"""
        return self.node_mapping
    
    def save_tree(self, filepath: str):
        """Save tree to file"""
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump({
                "tree": self.tree,
                "node_mapping": self.node_mapping
            }, f, indent=2, ensure_ascii=False)
    
    def load_tree(self, filepath: str):
        """Load tree from file"""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.tree = data["tree"]
            self.node_mapping = data["node_mapping"]
