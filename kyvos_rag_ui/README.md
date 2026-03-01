# Kyvos RAG UI - Plug & Play Web Interface

A modern, plug-and-play web interface for the Kyvos RAG system that can be easily integrated into your existing Kyvos dialogs runner or used as a standalone service.

## Features

- 🚀 **Plug & Play**: Easy integration with existing systems
- 📄 **Document Management**: Upload, index, and manage PDF documents
- 💬 **Real-time Chat**: Interactive dialog interface with context awareness
- 🌳 **Tree Visualization**: Interactive document tree structure viewer
- 📊 **Analytics**: Query performance and usage metrics
- 🔌 **REST API**: Full API for programmatic access
- 🎨 **Modern UI**: Clean, responsive React interface

## Quick Start

### Option 1: Standalone Service
```bash
cd kyvos_rag_ui
pip install -r requirements.txt
python main.py
```
Visit `http://localhost:8000`

### Option 2: Plugin Integration
```python
from kyvos_rag_ui import KyvosRAGUI

# Create UI plugin
ui = KyvosRAGUI(port=8080)
ui.start()

# Or integrate with existing FastAPI app
from kyvos_rag_ui.api import create_app
app = create_app()
```

## Architecture

```
kyvos_rag_ui/
├── backend/           # FastAPI backend
│   ├── api/          # API endpoints
│   ├── models/       # Data models
│   ├── services/     # Business logic
│   └── static/       # Static files
├── frontend/         # React frontend
│   ├── src/         # React components
│   ├── public/      # Public assets
│   └── build/       # Build output
└── plugin/          # Plugin integration layer
```

## API Endpoints

### Documents
- `POST /api/documents/upload` - Upload and index document
- `GET /api/documents` - List all documents
- `GET /api/documents/{id}` - Get document details
- `DELETE /api/documents/{id}` - Delete document

### Chat
- `POST /api/chat` - Send message with context
- `GET /api/chat/history` - Get chat history
- `DELETE /api/chat/history` - Clear chat history

### Tree Structure
- `GET /api/tree/{document_id}` - Get document tree
- `GET /api/tree/{document_id}/node/{node_id}` - Get specific node

## Integration Examples

### FastAPI Integration
```python
from fastapi import FastAPI
from kyvos_rag_ui.api import create_app

# Your existing app
app = FastAPI()

# Add Kyvos RAG UI routes
kyvos_app = create_app()
app.mount("/rag", kyvos_app)
```

### React Component Integration
```javascript
import { KyvosRAGChat } from 'kyvos-rag-ui/components';

function YourApp() {
  return (
    <KyvosRAGChat 
      apiUrl="http://localhost:8000/api"
      documentId="your-doc-id"
    />
  );
}
```

## Configuration

### Environment Variables
```bash
# Backend
OPENAI_API_KEY=your_key
KYVOS_RAG_MODEL=gpt-4
UI_PORT=8000
UI_HOST=localhost

# Frontend
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_WS_URL=ws://localhost:8000/ws
```

### Custom Configuration
```python
from kyvos_rag_ui import KyvosRAGUI, UIConfig

config = UIConfig(
    title="Custom RAG Interface",
    theme="dark",
    features={
        "document_upload": True,
        "tree_visualization": True,
        "analytics": False
    }
)

ui = KyvosRAGUI(config=config)
```

## Deployment

### Docker
```bash
docker build -t kyvos-rag-ui .
docker run -p 8000:8000 kyvos-rag-ui
```

### Docker Compose
```yaml
version: '3.8'
services:
  kyvos-rag-ui:
    build: .
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./data:/app/data
```

## Development

### Frontend Development
```bash
cd frontend
npm install
npm start
```

### Backend Development
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

## Plugin System

The UI includes a plugin system for easy integration:

### Available Plugins
- **Document Processor**: Custom document handling
- **Chat Enhancer**: Additional chat features
- **Analytics**: Usage tracking and metrics
- **Theme System**: Custom UI themes

### Creating Custom Plugins
```python
from kyvos_rag_ui.plugin import Plugin

class MyCustomPlugin(Plugin):
    def register_routes(self, app):
        @app.post("/api/custom")
        async def custom_endpoint():
            return {"message": "Custom plugin working"}
```

## Support

- 📖 [Documentation](https://docs.kyvos-rag-ui.com)
- 🐛 [Issue Tracker](https://github.com/yourorg/kyvos-rag-ui/issues)
- 💬 [Discord Community](https://discord.gg/kyvos)
