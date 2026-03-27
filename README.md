# Dawla — AI Document Assistant

A full-stack AI application for intelligent document analysis and presentation generation. Upload a PDF, ask questions about it using RAG, chat directly with the LLM, or let Auto mode route your query intelligently — then export the document's content as a PowerPoint presentation or explore the vector store visually.

---

## Features

- **PDF Upload & Indexing** — Upload any PDF; it gets chunked, embedded, and stored in a persistent local Chroma vector store
- **RAG Question Answering** — Ask questions about your document using Retrieval-Augmented Generation with MMR retrieval and a custom synthesis prompt
- **Direct LLM Chat** — Ask general questions directly from the model without document retrieval
- **Auto Mode** — A lightweight LLM router classifies each query and routes it to RAG or direct LLM automatically
- **PowerPoint Generation** — Generate a structured `.pptx` from the uploaded document in a single LLM call; always includes a mandatory comparison table slide
- **Sources Panel** — Every RAG answer shows the exact retrieved chunks with page numbers in an expandable side panel
- **Agent Flow Diagram** — Every AI response shows a robot→document→user SVG diagram with an animated dot indicating which path was taken
- **Vector DB Tab** — Visual exploration of the indexed vector store: chunk grid, chunks-per-page bar chart, and a cosine similarity heatmap

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI |
| AI / LLM | Ollama — Gemma3 27B |
| Embeddings | Ollama — BGE-M3 |
| RAG | LangChain, Chroma (persistent vector store) |
| PPT Generation | python-pptx |
| Frontend | React 18, Vite, react-markdown |

---

## Project Structure

```
Dawla/
├── main.py              # FastAPI app — registers all routers
├── config.py            # LLM + embeddings config (shared globals)
├── tools.py             # Core functions: _rag_query, direct_query, generate_ppt_file
├── vectorstore.py       # Chroma vector store management
├── pdf_service.py       # PDF loading, chunking, indexing pipeline
├── ppt_service.py       # Slide JSON → .pptx generation (bullet + table slides)
├── run.py               # Backend entry point (python run.py)
├── requirements.txt     # Python dependencies
├── project_map.json     # Project map (files, functions, data flows)
│
├── routes/
│   ├── upload.py        # POST /upload_pdf/  GET /chunks/  GET /similarity/
│   ├── ask_modes.py     # GET /ask_rag/  GET /ask_direct/
│   ├── qa.py            # GET /ask/  (LLM-based intent router)
│   └── ppt.py           # GET /ppt/
│
├── Dockerfile           # Backend container
├── docker-compose.yml   # Orchestrates backend + frontend
├── .dockerignore
│
└── frontend/
    ├── Dockerfile       # Multi-stage: Vite build → nginx serve
    ├── nginx.conf       # SPA routing config
    ├── index.html       # Vite entry point
    ├── vite.config.js   # Port 3000
    ├── package.json
    └── src/
        ├── main.jsx     # React DOM root
        ├── App.jsx      # All components and logic
        ├── App.css      # Full design system
        └── index.css    # Global body reset
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/upload_pdf/` | Upload and index a PDF |
| `GET` | `/chunks/` | Return all indexed chunks with page and length metadata |
| `GET` | `/similarity/` | Return n×n cosine similarity matrix for all chunk embeddings |
| `GET` | `/ask_rag/?query=` | RAG answer with retrieved chunks |
| `GET` | `/ask_direct/?query=` | Direct LLM answer |
| `GET` | `/ask/?query=` | Auto-routed answer (LLM classifies intent, routes to RAG or direct) |
| `GET` | `/ppt/` | Generate and download `.pptx` from uploaded document |

---

## How RAG Works

```
User query
    │
    ▼
Chroma vector store
    │  fetch_k=20 candidates by cosine similarity
    ▼
MMR selection (Maximal Marginal Relevance)
    │  k=6 most diverse chunks
    ▼
Custom QA prompt
    │  instructs LLM to synthesise across all passages
    ▼
Gemma3 27B → answer
    │
    ▼
Response: { answer, tool, source_file, chunks[] }
```

MMR is used instead of plain top-k similarity to prevent all retrieved chunks from coming from the same section of the document.

---

## How Auto Routing Works

```
User query
    │
    ▼
Docs uploaded?
    ├── No  → direct_query (LLM answers from general knowledge)
    └── Yes → router_llm classifies intent
                  │
                  ├── "document" → _rag_query (RAG pipeline)
                  └── "direct"   → direct_query (LLM only)
```

The router makes a lightweight LLM call asking for a single-word classification (`"document"` or `"direct"`), then dispatches accordingly. This avoids relying on structured tool-call output which Gemma3 via Ollama does not emit reliably.

---

## How PPT Generation Works

```
all_docs (uploaded chunks)
    │  up to 12,000 chars of page_content
    ▼
Single LLM call with structured prompt
    │  returns JSON: { slides: [{ title, bullets[] } | { title, table: { headers, rows } }] }
    ▼
ppt_service.create_ppt()
    │  _add_bullet_slide() for regular slides
    │  _add_table_slide() for the mandatory comparison table slide
    ▼
presentation_output.pptx → FileResponse download
```

The prompt mandates exactly one comparison table slide placed in the middle of the deck, comparing at least two meaningful dimensions from the document content.

---

## How the Vector DB Tab Works

```
GET /chunks/
    │  returns all_docs metadata (page, length, content)
    ▼
Chunk grid + bar chart rendered in frontend

GET /similarity/
    │  pulls stored embeddings from Chroma collection
    │  computes n×n cosine similarity matrix with numpy
    ▼
Canvas-rendered heatmap
    │  colour scale: 0.0 → near-black, 1.0 → teal
    │  hover tooltip: chunk indices, pages, similarity value
```

The Vector DB tab is only accessible after a document has been uploaded and indexed.

---

## Setup

### Prerequisites

- [Ollama](https://ollama.ai) running locally with the required models pulled:

```bash
ollama pull gemma3:27b-cloud
ollama pull embeddinggemma:latest
```

---

### Option A — Docker (recommended)

**1. Install Docker Desktop**

Download and install [Docker Desktop](https://www.docker.com/products/docker-desktop) for Windows, then start it.

**2. Build and run**

```bash
docker compose up --build
```

Both services start automatically:

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |

The backend connects to your host machine's Ollama via `host.docker.internal:11434` — no extra configuration needed on Windows.

**3. Stop**

```bash
docker compose down
```

The `chroma_store/` vector store is mounted as a volume, so your indexed documents survive container restarts and rebuilds.

---

### Option B — Local (manual)

**Prerequisites:** Python 3.10+, Node.js 18+

**Backend**

```bash
pip install -r requirements.txt
python run.py
# → http://localhost:8000
```

**Frontend**

```bash
cd frontend
npm install
npm run dev
# → http://localhost:3000
```

---

## Frontend Overview

The UI is built with React + Vite and features:

- **Left sidebar** — PDF upload (drag & drop), answer mode toggle (RAG / Direct / Auto), PPT export, status badges
- **Chat tab** — markdown-rendered AI responses, agent flow diagram below each message, sources panel for RAG answers
- **Vector DB tab** — stats row, chunks-per-page bar chart, cosine similarity heatmap, searchable chunk grid; locked until a document is uploaded
- **Agent flow diagram** — SVG with robot/document/user nodes; active path lights up in teal with an animated travelling dot
- **Sources panel** — slide-in right panel showing retrieved chunks per RAG answer, each collapsible with page number badge

No external UI libraries — pure CSS with glassmorphism, animated background orbs, and the Outfit + DM Mono font pairing.
