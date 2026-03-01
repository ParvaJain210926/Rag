"""
LLM client for Kyvos RAG system
"""

import asyncio
import json
from typing import Optional, Dict, Any
from openai import AsyncOpenAI
from .config import LLMConfig

class LLMClient:
    """Async LLM client for reasoning-based retrieval"""
    
    def __init__(self, config: LLMConfig):
        self.config = config
        self.client = AsyncOpenAI(
            api_key=config.api_key,
            base_url=config.base_url
        )
    
    async def call_llm(self, prompt: str, **kwargs) -> str:
        """Call LLM with prompt"""
        try:
            response = await self.client.chat.completions.create(
                model=kwargs.get('model', self.config.model),
                messages=[{"role": "user", "content": prompt}],
                temperature=kwargs.get('temperature', self.config.temperature),
                max_tokens=kwargs.get('max_tokens', self.config.max_tokens)
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"LLM call failed: {str(e)}")
    
    async def extract_structure(self, text: str) -> Dict[str, Any]:
        """Extract document structure from text"""
        prompt = f"""
        Analyze the following document text and extract its hierarchical structure.
        Identify sections, subsections, and their relationships.
        
        Text: {text[:4000]}
        
        Return a JSON structure with:
        {{
            "title": "Document title",
            "sections": [
                {{
                    "title": "Section title",
                    "level": 1,
                    "start_page": 1,
                    "summary": "Brief summary of this section"
                }}
            ]
        }}
        """
        
        response = await self.call_llm(prompt)
        return self._extract_json(response)
    
    async def generate_summary(self, text: str, max_length: int = 200) -> str:
        """Generate summary for text"""
        prompt = f"""
        Summarize the following text in {max_length} characters or less:
        
        {text}
        
        Provide a concise summary that captures the main points.
        """
        
        return await self.call_llm(prompt)
    
    async def search_tree(self, query: str, tree_structure: str) -> Dict[str, Any]:
        """Search tree structure for relevant nodes"""
        prompt = f"""
        You are given a question and a tree structure of a document.
        Each node contains a node id, node title, and a corresponding summary.
        Your task is to find all nodes that are likely to contain the answer to the question.
        
        Question: {query}
        
        Document tree structure:
        {tree_structure}
        
        Please reply in the following JSON format:
        {{
            "thinking": "<Your thinking process on which nodes are relevant to the question>",
            "node_list": ["node_id_1", "node_id_2", ..., "node_id_n"]
        }}
        Directly return the final JSON structure. Do not output anything else.
        """
        
        response = await self.call_llm(prompt)
        return self._extract_json(response)
    
    async def generate_answer(self, query: str, context: str) -> str:
        """Generate answer based on context"""
        prompt = f"""
        Answer the question based on the context provided:
        
        Question: {query}
        Context: {context}
        
        Provide a clear, concise answer based only on the context provided.
        If the context doesn't contain the answer, say "I cannot find the answer in the provided context."
        """
        
        return await self.call_llm(prompt)
    
    def _extract_json(self, text: str) -> Dict[str, Any]:
        """Extract JSON from LLM response"""
        try:
            # Try to find JSON in the response
            import re
            json_match = re.search(r'\{.*\}', text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            return json.loads(text)
        except json.JSONDecodeError:
            return {"error": "Failed to parse JSON", "raw_response": text}
