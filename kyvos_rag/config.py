"""
Configuration for Kyvos RAG system
"""

import os
from dataclasses import dataclass
from typing import Optional, Dict, Any

@dataclass
class LLMConfig:
    """LLM configuration"""
    api_key: str
    model: str = "gpt-4"
    temperature: float = 0.0
    max_tokens: int = 4000
    base_url: Optional[str] = None

@dataclass
class IndexingConfig:
    """Document indexing configuration"""
    max_pages_per_node: int = 10
    max_tokens_per_node: int = 8000
    include_summaries: bool = True
    include_node_ids: bool = True
    toc_check_pages: int = 20

@dataclass
class RetrievalConfig:
    """Retrieval configuration"""
    max_nodes_to_retrieve: int = 5
    include_reasoning: bool = True
    context_threshold: float = 0.7

@dataclass
class KyvosRAGConfig:
    """Main configuration"""
    llm: LLMConfig
    indexing: IndexingConfig = IndexingConfig()
    retrieval: RetrievalConfig = RetrievalConfig()
    
    @classmethod
    def from_env(cls, api_key_env: str = "OPENAI_API_KEY"):
        """Create config from environment variables"""
        api_key = os.getenv(api_key_env)
        if not api_key:
            raise ValueError(f"API key not found in environment variable: {api_key_env}")
        
        llm_config = LLMConfig(
            api_key=api_key,
            model=os.getenv("KYVOS_RAG_MODEL", "gpt-4"),
            temperature=float(os.getenv("KYVOS_RAG_TEMPERATURE", "0.0")),
            base_url=os.getenv("KYVOS_RAG_BASE_URL")
        )
        
        return cls(llm=llm_config)
