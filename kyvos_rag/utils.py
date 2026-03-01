"""
Utility functions for Kyvos RAG system
"""

import json
import re
import asyncio
import fitz  # PyMuPDF
from typing import List, Dict, Any, Optional, Tuple
import tiktoken

def extract_text_from_pdf(pdf_path: str) -> List[Tuple[str, int]]:
    """Extract text from PDF pages with page numbers"""
    document = fitz.open(pdf_path)
    pages = []
    
    for page_num in range(len(document)):
        page = document[page_num]
        text = page.get_text()
        if text.strip():
            pages.append((text, page_num + 1))
    
    document.close()
    return pages

def count_tokens(text: str, model: str = "gpt-4") -> int:
    """Count tokens in text using tiktoken"""
    try:
        encoding = tiktoken.encoding_for_model(model)
        return len(encoding.encode(text))
    except:
        # Fallback to rough estimation
        return len(text.split()) * 1.3

def clean_text(text: str) -> str:
    """Clean and normalize text"""
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove page numbers and headers/footers patterns
    text = re.sub(r'Page \d+ of \d+', '', text)
    text = re.sub(r'^\d+\s*$', '', text, flags=re.MULTILINE)
    return text.strip()

def extract_json(text: str) -> Dict[str, Any]:
    """Extract JSON from LLM response"""
    try:
        # Try to find JSON in the response
        json_match = re.search(r'\{.*\}', text, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        return json.loads(text)
    except json.JSONDecodeError:
        return {}

def create_node_mapping(tree: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Create a mapping from node_id to node for quick lookup"""
    mapping = {}
    
    def traverse_nodes(nodes):
        for node in nodes:
            if 'node_id' in node:
                mapping[node['node_id']] = node
            if 'nodes' in node:
                traverse_nodes(node['nodes'])
    
    traverse_nodes(tree)
    return mapping

def remove_fields(tree: List[Dict[str, Any]], fields: List[str]) -> List[Dict[str, Any]]:
    """Remove specified fields from tree nodes"""
    tree_copy = json.loads(json.dumps(tree))  # Deep copy
    
    def remove_from_nodes(nodes):
        for node in nodes:
            for field in fields:
                node.pop(field, None)
            if 'nodes' in node:
                remove_from_nodes(node['nodes'])
    
    remove_from_nodes(tree_copy)
    return tree_copy

def print_tree(tree: List[Dict[str, Any]], indent: int = 0):
    """Print tree structure for debugging"""
    for node in tree:
        prefix = "  " * indent
        title = node.get('title', 'No title')
        node_id = node.get('node_id', 'No ID')
        summary = node.get('summary', '')[:100] + '...' if node.get('summary') else ''
        
        print(f"{prefix}- {title} (ID: {node_id})")
        if summary:
            print(f"{prefix}  {summary}")
        
        if 'nodes' in node:
            print_tree(node['nodes'], indent + 1)

def print_wrapped(text: str, width: int = 80):
    """Print text with word wrapping"""
    words = text.split()
    current_line = []
    current_length = 0
    
    for word in words:
        if current_length + len(word) + 1 <= width:
            current_line.append(word)
            current_length += len(word) + 1
        else:
            print(' '.join(current_line))
            current_line = [word]
            current_length = len(word)
    
    if current_line:
        print(' '.join(current_line))
