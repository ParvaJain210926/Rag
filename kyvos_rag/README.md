# Kyvos RAG - Reasoning-based Document Retrieval

A PageIndex-inspired vectorless RAG system specifically designed for Kyvos Dialogs runner. This system uses reasoning-based retrieval instead of vector similarity search for more accurate and context-aware document analysis.

## Features

- **🌲 Tree-based Indexing**: Creates hierarchical document structure without chunking
- **🧠 Reasoning-based Retrieval**: Uses LLM reasoning to find relevant content
- **🚫 No Vector Database**: Eliminates need for vector stores and similarity search
- **💬 Dialog Integration**: Built specifically for conversational AI systems
- **📄 PDF Support**: Direct PDF processing with structure extraction
- **⚡ Async Processing**: Fast, concurrent document processing

## Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Environment Setup

Create a `.env` file:
```bash
OPENAI_API_KEY=your_openai_api_key_here
KYVOS_RAG_MODEL=gpt-4  # Optional, defaults to gpt-4
KYVOS_RAG_TEMPERATURE=0.0  # Optional
```

### Basic Usage

```python
import asyncio
from kyvos_rag import KyvosRAG

async def main():
    # Create RAG system
    rag = KyvosRAG.from_env()
    
    # Index a document
    await rag.index_document("document.pdf", "index.json")
    
    # Query the document
    result = await rag.query("What are the main findings?")
    print(result['answer'])

asyncio.run(main())
```

### Dialog Integration

```python
from kyvos_rag.kyvos_integration import KyvosDialogRAG

# Create dialog-enabled RAG
rag = KyvosRAG.from_env()
dialog_rag = KyvosDialogRAG(rag)

# Load indexed document
rag.load_index("index.json")

# Process query with dialog context
dialog_history = [
    {"question": "What is this about?", "answer": "Machine learning"}
]
result = await dialog_rag.process_dialog_query(
    "Which models work best?", 
    dialog_history
)
```

## Architecture

### Core Components

1. **TreeIndex**: Builds hierarchical document structure
2. **ReasoningRetriever**: Performs LLM-based tree search
3. **LLMClient**: Handles LLM interactions
4. **KyvosDialogRAG**: Dialog-specific integration layer

### Workflow

1. **Document Processing**: Extract text and structure from PDF
2. **Tree Building**: Create hierarchical index with summaries
3. **Reasoning Search**: Use LLM to find relevant tree nodes
4. **Context Extraction**: Gather content from relevant nodes
5. **Answer Generation**: Generate response based on retrieved context

## API Reference

### KyvosRAG

Main class for document indexing and retrieval.

```python
rag = KyvosRAG.from_env()
await rag.index_document(pdf_path, save_path)
result = await rag.query(question)
rag.load_index(index_path)
```

### KyvosDialogRAG

Dialog-specific integration.

```python
dialog_rag = KyvosDialogRAG(rag)
result = await dialog_rag.process_dialog_query(query, history)
kyvos_format = dialog_rag.export_dialog_format(result)
```

### KyvosDocumentManager

Document registry and management.

```python
manager = KyvosDocumentManager()
manager.register_document(doc_id, pdf_path, metadata)
await manager.index_document(doc_id, rag)
```

## Configuration

### LLM Config
```python
from kyvos_rag.config import LLMConfig

llm_config = LLMConfig(
    api_key="your_key",
    model="gpt-4",
    temperature=0.0,
    max_tokens=4000
)
```

### Indexing Config
```python
from kyvos_rag.config import IndexingConfig

index_config = IndexingConfig(
    max_pages_per_node=10,
    max_tokens_per_node=8000,
    include_summaries=True
)
```

### Retrieval Config
```python
from kyvos_rag.config import RetrievalConfig

retrieval_config = RetrievalConfig(
    max_nodes_to_retrieve=5,
    include_reasoning=True
)
```

## Examples

See `example_usage.py` for complete examples including:
- Basic document indexing and querying
- Dialog integration with context
- Batch processing multiple sessions
- Document management

## Comparison with Traditional RAG

| Feature | Traditional RAG | Kyvos RAG |
|---------|----------------|-----------|
| Vector Database | Required | Not used |
| Document Chunking | Fixed-size chunks | Natural sections |
| Retrieval Method | Semantic similarity | Reasoning-based |
| Context Preservation | Limited | Hierarchical |
| Explainability | Low | High |
| Long Documents | Challenging | Optimized |

## Advanced Usage

### Custom LLM Integration

```python
from kyvos_rag.llm_client import LLMClient
from kyvos_rag.config import LLMConfig

config = LLMConfig(
    api_key="your_key",
    base_url="https://your-api-endpoint.com",
    model="your-custom-model"
)

client = LLMClient(config)
rag = KyvosRAG(config)
```

### Batch Document Processing

```python
documents = ["doc1.pdf", "doc2.pdf", "doc3.pdf"]
for doc in documents:
    await rag.index_document(doc, f"{doc}_index.json")
```

### Custom Tree Structure

```python
# Access and modify tree structure
tree = rag.tree_index.get_tree()
node = rag.tree_index.get_node("0001")
print(f"Node: {node['title']}")
```

## Performance Tips

1. **Index Caching**: Save and reuse indexes for frequently accessed documents
2. **Batch Queries**: Use `batch_query()` for multiple questions
3. **Context Limits**: Adjust `max_tokens_per_node` for your document size
4. **LLM Selection**: Use faster models for structure extraction, reasoning models for retrieval

## Troubleshooting

### Common Issues

1. **API Key Errors**: Ensure OPENAI_API_KEY is set in environment
2. **PDF Parsing**: Some PDFs may need preprocessing for better text extraction
3. **Memory Usage**: Large documents may require token limits adjustment
4. **Slow Processing**: Consider using faster LLMs for indexing phase

### Debug Mode

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Support

For issues and questions:
- Create an issue on GitHub
- Check the examples directory
- Review the API documentation
