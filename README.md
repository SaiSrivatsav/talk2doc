# 📄 Talk 2 Doc — AI-Powered Document Q&A with Vision

**Talk 2 Doc** is a full-stack Retrieval-Augmented Generation (RAG) application that lets you upload documents and have an intelligent conversation with their contents. Unlike traditional RAG systems that only process selectable text, Talk 2 Doc uses **AWS Bedrock Claude Vision AI** to extract and understand **images, tables, charts, and diagrams** embedded within your documents — making it a truly comprehensive document intelligence platform.

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-19-61dafb?logo=react&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.135-009688?logo=fastapi&logoColor=white)
![AWS Bedrock](https://img.shields.io/badge/AWS_Bedrock-Claude_Sonnet-FF9900?logo=amazon-aws&logoColor=white)
![Pinecone](https://img.shields.io/badge/Pinecone-Vector_DB-000000?logo=pinecone&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1.2-1C3C3C?logo=langchain&logoColor=white)

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| **📷 Vision AI Extraction** | Extracts and describes images, diagrams, and charts from PDFs and DOCX files using Claude's multimodal vision capabilities |
| **📊 Table Recognition** | Detects and converts tables to structured Markdown format using `pdfplumber` (PDF) and `python-docx` (DOCX), preserving data integrity |
| **💬 Conversational RAG** | Multi-turn chat with session memory — ask follow-up questions that reference previous answers |
| **🔍 Source Citations** | Every answer includes clickable source references showing which document and page the information came from |
| **📁 Multi-Format Support** | Upload **PDF**, **DOCX**, **CSV**, and **TXT** files (up to 200 MB each) |
| **🎨 Modern Dark UI** | Sleek dark-themed React interface with drag-and-drop upload, typing indicators, and markdown-rendered responses |
| **📈 Storage Management** | Real-time stats dashboard showing document count, vector count, and Pinecone free-tier usage guidance |
| **🗑️ Document Management** | Delete individual documents and their associated vectors from the sidebar |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        FRONTEND                              │
│                   React 19 + Vite (Port 5174)                │
│                                                              │
│  ┌────────────┐  ┌─────────────────┐  ┌──────────────────┐  │
│  │  Sidebar    │  │  ChatInterface   │  │   FileUpload     │  │
│  │  - Docs     │  │  - Messages      │  │   - Drag & Drop  │  │
│  │  - Stats    │  │  - Markdown      │  │   - Progress     │  │
│  │  - Delete   │  │  - Sources       │  │   - Validation   │  │
│  └────────────┘  └─────────────────┘  └──────────────────┘  │
└──────────────────────────┬──────────────────────────────────┘
                           │ /api/* (Vite Proxy)
┌──────────────────────────▼──────────────────────────────────┐
│                        BACKEND                               │
│                  FastAPI + Uvicorn (Port 8001)                │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                  Document Processor                    │   │
│  │                                                        │   │
│  │  PDF:  PyMuPDF (images) + pdfplumber (tables) + text  │   │
│  │  DOCX: python-docx (text + tables + embedded images)  │   │
│  │  CSV:  pandas-free Markdown table conversion          │   │
│  │  TXT:  Direct text ingestion                          │   │
│  │                                                        │   │
│  │  Images → AWS Bedrock Claude Vision → Text Description│   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────┐  │
│  │  RAG Chain      │  │  Vector Store   │  │  Session Mgmt│  │
│  │  LangChain 1.2  │  │  Pinecone       │  │  In-Memory   │  │
│  │  + Bedrock LLM  │  │  1024-dim       │  │  Chat History│  │
│  └────────────────┘  └────────────────┘  └──────────────┘  │
└──────────────────────────────────────────────────────────────┘
                           │                    │
              ┌────────────▼────┐    ┌──────────▼──────────┐
              │  AWS Bedrock     │    │  Pinecone            │
              │                  │    │                      │
              │  Claude Sonnet   │    │  talk2doc-index      │
              │  (LLM + Vision)  │    │  1024 dimensions     │
              │                  │    │  Serverless (Free)   │
              │  Titan Embed v2  │    │                      │
              │  (Embeddings)    │    │                      │
              └──────────────────┘    └──────────────────────┘
```

---

## 📂 Project Structure

```
talk2doc/
├── README.md
├── backend/
│   ├── config.py                  # Environment variables & app configuration
│   ├── main.py                    # FastAPI application, endpoints, CORS setup
│   ├── uploads/                   # Temporary file storage (auto-created)
│   └── rag/
│       ├── __init__.py
│       ├── chain.py               # LangChain RAG chain with session memory
│       ├── document_processor.py  # Multi-modal document loading & chunking
│       └── vector_store.py        # Pinecone vector store with ALPN fix
└── frontend/
    ├── index.html                 # HTML entry point
    ├── package.json               # npm dependencies
    ├── vite.config.js             # Vite dev server & proxy configuration
    └── src/
        ├── main.jsx               # React root render
        ├── App.jsx                # Main layout with Logo, header, badges
        ├── App.css                # App-level styles (header, badges, layout)
        ├── index.css              # Global styles (dark theme, fonts, scrollbar)
        ├── api.js                 # API client with robust error handling
        └── components/
            ├── FileUpload.jsx     # Drag-and-drop file upload with validation
            ├── FileUpload.css
            ├── ChatInterface.jsx  # Chat UI with markdown, sources, typing dots
            ├── ChatInterface.css
            ├── Sidebar.jsx        # Document list, stats, delete management
            └── Sidebar.css
```

---

## 🛠️ Tech Stack

### Backend
| Technology | Purpose |
|------------|---------|
| **Python 3.12** | Runtime |
| **FastAPI** | Async REST API framework |
| **Uvicorn** | ASGI server |
| **LangChain 1.2** | RAG orchestration, chain composition, session memory |
| **langchain-aws** | AWS Bedrock LLM & embeddings integration |
| **langchain-pinecone** | Pinecone vector store adapter |
| **PyMuPDF (fitz)** | PDF image extraction (per-page raster images) |
| **pdfplumber** | PDF table detection & extraction |
| **python-docx** | DOCX text, table, and embedded image extraction |
| **boto3** | AWS SDK for Bedrock Converse API (Vision) |
| **python-dotenv** | Environment variable loading |

### Frontend
| Technology | Purpose |
|------------|---------|
| **React 19** | UI framework |
| **Vite 6** | Build tool & dev server with API proxy |
| **react-markdown** | Markdown rendering in chat responses |

### Cloud Services
| Service | Purpose |
|---------|---------|
| **AWS Bedrock — Claude Sonnet 4.5** | LLM for Q&A and Vision AI for image description |
| **AWS Bedrock — Titan Embed Text v2** | Text embeddings (1024 dimensions) |
| **Pinecone (Serverless)** | Vector database for document chunk storage & retrieval |

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.12+** installed
- **Node.js 18+** and npm installed
- **AWS Account** with Bedrock access enabled (Claude Sonnet + Titan Embeddings)
- **Pinecone Account** (free tier works) with an API key
- **Git** and **GitHub CLI** (`gh`) installed

### 1. Clone the Repository

```bash
git clone https://github.com/SaiSrivatsav/talk2doc.git
cd talk2doc
```

### 2. Configure Environment Variables

Create a `.env` file in the project root (or the backend will also look in a sibling `o2c-ai-suite/` directory):

```bash
# talk2doc/.env

# AWS Credentials
AWS_ACCESS_KEY_ID=your_aws_access_key
AWS_SECRET_ACCESS_KEY=your_aws_secret_key
AWS_REGION=us-east-1

# Bedrock Models
BEDROCK_MODEL_ID=us.anthropic.claude-sonnet-4-5-20250929-v1:0
BEDROCK_EMBEDDING_MODEL_ID=amazon.titan-embed-text-v2:0

# Pinecone
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_T2D=talk2doc-index

# Optional: RAG tuning
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
RETRIEVER_TOP_K=5
```

### 3. Setup Backend

```bash
cd backend

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate          # Windows

# Install dependencies
pip install fastapi uvicorn python-dotenv python-multipart \
  langchain langchain-core langchain-community langchain-aws \
  langchain-pinecone pinecone-client \
  PyMuPDF pdfplumber python-docx boto3

# Start the server
python -m uvicorn main:app --host 0.0.0.0 --port 8001
```

The backend will start at **http://localhost:8001**. On first launch, it automatically creates the Pinecone index if it doesn't exist.

### 4. Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will start at **http://localhost:5174** with API requests proxied to the backend.

### 5. Open the App

Navigate to **http://localhost:5174** in your browser. You'll see the Talk 2 Doc interface ready for document uploads.

---

## 📖 API Reference

All endpoints are prefixed with `/api`.

### Health Check
```
GET /api/health
→ { "status": "ok", "service": "talk2doc" }
```

### Upload Document
```
POST /api/upload
Content-Type: multipart/form-data
Body: file=<your_file>

→ {
    "document_id": "uuid",
    "filename": "report.pdf",
    "chunks": 47,
    "uploaded_at": "2026-03-14T14:30:00Z",
    "file_size_mb": 2.35
  }
```

### List Documents
```
GET /api/documents
→ [ { "document_id": "...", "filename": "...", "chunks": 47, ... }, ... ]
```

### Delete Document
```
DELETE /api/documents/{document_id}
→ { "message": "Deleted 'report.pdf' (47 vectors removed)" }
```

### Chat
```
POST /api/chat
Content-Type: application/json
Body: { "message": "What are the key findings?", "session_id": "optional-uuid" }

→ {
    "answer": "Based on the document...",
    "session_id": "uuid",
    "sources": [
      { "document": "report.pdf", "page": 3, "chunk": 12 }
    ]
  }
```

### Delete Chat Session
```
DELETE /api/sessions/{session_id}
→ { "message": "Session 'uuid' cleared" }
```

### Stats
```
GET /api/stats
→ {
    "documents": 3,
    "index": { "total_vectors": 142, "dimension": 1024 },
    "storage_guidance": "Pinecone free tier: 2 GB..."
  }
```

---

## 🔬 How Document Processing Works

Talk 2 Doc's enhanced document processor goes beyond simple text extraction:

### PDF Processing Pipeline
1. **Text Extraction** — Standard text content extracted per page
2. **Table Detection** — `pdfplumber` scans each page for tables and converts them to Markdown format with headers and rows
3. **Image Extraction** — `PyMuPDF` extracts embedded images from each page (skipping icons < 5KB)
4. **Vision AI Description** — Each extracted image is sent to Claude Vision via the Bedrock Converse API, which returns detailed descriptions including:
   - Text visible in the image
   - Table data reproduced in Markdown
   - Chart/graph interpretation with data points
   - Diagram explanations
5. **Content Merging** — Text + tables + image descriptions are merged per page into unified `Document` objects
6. **Chunking** — Merged content is split using `RecursiveCharacterTextSplitter` (1000 chars, 200 overlap)

### DOCX Processing Pipeline
1. **Body Walking** — Iterates through paragraphs and tables in document order
2. **Table Conversion** — Each table is converted to Markdown format
3. **Embedded Image Extraction** — Images referenced in paragraph runs are extracted via relationship IDs
4. **Vision AI Description** — Same Claude Vision pipeline as PDF
5. **Chunking** — Same recursive splitting

### CSV Processing
- Entire CSV is converted to a Markdown table (preserving column structure)
- Chunked into overlapping segments for retrieval

### TXT Processing
- Direct text ingestion and chunking

---

## 🧠 RAG Chain Details

The RAG chain is built with LangChain 1.2 and includes:

- **Retriever**: Pinecone vector store with top-K similarity search (default K=5)
- **History-Aware Retriever**: Reformulates questions based on chat history for better context
- **QA Prompt**: Custom system prompt that instructs the LLM to:
  - Answer strictly from retrieved context
  - Treat image descriptions, table data, and chart interpretations as first-class content
  - Cite specific pages and documents
  - Admit when information is not available
- **Session Memory**: In-memory chat history keyed by session ID for multi-turn conversations

---

## ⚙️ Configuration

All configuration is managed through environment variables (loaded from `.env`):

| Variable | Default | Description |
|----------|---------|-------------|
| `AWS_ACCESS_KEY_ID` | — | AWS IAM access key |
| `AWS_SECRET_ACCESS_KEY` | — | AWS IAM secret key |
| `AWS_REGION` | `us-east-1` | AWS region for Bedrock |
| `BEDROCK_MODEL_ID` | `us.anthropic.claude-sonnet-4-5-20250929-v1:0` | Claude model for Q&A |
| `BEDROCK_EMBEDDING_MODEL_ID` | `amazon.titan-embed-text-v2:0` | Embedding model (1024 dims) |
| `BEDROCK_VISION_MODEL_ID` | Same as `BEDROCK_MODEL_ID` | Claude model for image description |
| `PINECONE_API_KEY` | — | Pinecone API key |
| `PINECONE_INDEX_T2D` | `talk2doc-index` | Pinecone index name |
| `CHUNK_SIZE` | `1000` | Text chunk size in characters |
| `CHUNK_OVERLAP` | `200` | Overlap between chunks |
| `RETRIEVER_TOP_K` | `5` | Number of chunks retrieved per query |

---

## 🖥️ Screenshots

### Upload & Chat Interface
The app features a dark-themed UI with three main panels:
- **Left Sidebar** — Document list with delete buttons, vector stats, and supported formats
- **Center Top** — Drag-and-drop file upload zone with Vision AI processing indicator
- **Center Bottom** — Conversational chat with markdown rendering, source citations, and typing animation

### Feature Badges
The header displays capability badges: **Vision AI**, **Tables**, **Charts** — indicating the enhanced extraction capabilities.

---

## 🔒 Security Notes

- AWS credentials are loaded from environment variables (never hardcoded)
- File uploads are validated for type and size before processing
- Temporary files are cleaned up after processing
- CORS is restricted to `localhost:5174` and `127.0.0.1:5174`
- Pinecone storage usage is monitored to prevent exceeding free-tier limits

---

## 📋 Supported File Types

| Format | Max Size | Extraction Capabilities |
|--------|----------|------------------------|
| **PDF** | 200 MB | Text + Tables + Images + Charts (Vision AI) |
| **DOCX** | 200 MB | Text + Tables + Embedded Images (Vision AI) |
| **CSV** | 200 MB | Full table structure preserved as Markdown |
| **TXT** | 200 MB | Plain text content |

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| `python-multipart` error on startup | Run `pip install python-multipart` |
| Pinecone connection fails | Verify `PINECONE_API_KEY` in `.env` and check network |
| Bedrock model not found | Ensure your AWS account has access to `claude-sonnet-4-5` in your region |
| Images not extracted from PDF | Ensure `PyMuPDF` is installed (`pip install PyMuPDF`) |
| ALPN/HTTP2 errors with Pinecone | The app includes an automatic HTTP/1.1 fallback patch |
| Frontend can't reach backend | Verify backend is running on port 8001 and Vite proxy is configured |

---

## 🛣️ Roadmap

- [ ] Persistent document storage (database-backed instead of in-memory registry)
- [ ] OCR support for scanned PDFs (Tesseract / Amazon Textract)
- [ ] PowerPoint (.pptx) and Excel (.xlsx) support
- [ ] Streaming chat responses (SSE)
- [ ] Multi-user authentication
- [ ] Docker Compose for one-command deployment
- [ ] Export chat history as PDF

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 🙏 Acknowledgements

- [AWS Bedrock](https://aws.amazon.com/bedrock/) — Foundation models as a service
- [Pinecone](https://www.pinecone.io/) — Serverless vector database
- [LangChain](https://www.langchain.com/) — LLM application framework
- [PyMuPDF](https://pymupdf.readthedocs.io/) — PDF image extraction
- [pdfplumber](https://github.com/jsvine/pdfplumber) — PDF table detection
- [python-docx](https://python-docx.readthedocs.io/) — DOCX processing

---

<p align="center">
  Built with ❤️ by <a href="https://github.com/SaiSrivatsav">Sai Srivatsav</a>
</p>
