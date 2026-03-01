"""
Configuration models for Kyvos RAG UI
"""

from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    """Application settings"""
    
    # Server configuration
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    
    # OpenAI configuration
    openai_api_key: str
    openai_model: str = "gpt-4"
    openai_temperature: float = 0.0
    openai_max_tokens: int = 4000
    
    # Document storage
    document_storage_path: str = "./data/documents"
    index_storage_path: str = "./data/indexes"
    max_file_size: int = 50 * 1024 * 1024  # 50MB
    
    # RAG configuration
    max_pages_per_node: int = 10
    max_tokens_per_node: int = 8000
    max_nodes_to_retrieve: int = 5
    include_summaries: bool = True
    
    # Chat configuration
    max_chat_history: int = 50
    session_timeout: int = 3600  # 1 hour
    
    # Analytics
    enable_analytics: bool = True
    analytics_storage: str = "./data/analytics"
    
    # Redis (optional, for production)
    redis_url: Optional[str] = None
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Ensure directories exist
        os.makedirs(self.document_storage_path, exist_ok=True)
        os.makedirs(self.index_storage_path, exist_ok=True)
        if self.enable_analytics:
            os.makedirs(self.analytics_storage, exist_ok=True)

class UIConfig:
    """UI configuration"""
    
    def __init__(self):
        self.title = "Kyvos RAG UI"
        self.theme = "light"
        self.features = {
            "document_upload": True,
            "tree_visualization": True,
            "analytics": True,
            "export_results": True,
            "batch_queries": True
        }
        self.ui_settings = {
            "max_upload_size": "50MB",
            "supported_formats": [".pdf"],
            "default_model": "gpt-4",
            "chat_placeholder": "Ask about your documents..."
        }
