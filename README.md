# DeepRAGent

A minimal RAG + Agent prototype powered by DeepSeek. Ask questions against your local documents, get grounded answers with citations, and let the agent perform lightweight tool operations.

## Features

- **RAG pipeline** — ingest local docs (Markdown, PDF, TXT), chunk, embed, and retrieve relevant context
- **Agent loop** — intent routing with DeepSeek Function Calling for tool execution (summarize, translate, look up time/weather, etc.)
- **Hybrid flow** — agent decides whether to retrieve before answering, or to post-process retrieval results
- **Local-first** — embeddings and vector store run locally; only LLM calls go to DeepSeek API

## Quick start

```bash
pip install uv
uv sync
cp .env.example .env   # fill in DEEPSEEK_API_KEY
uv run python -m deepragent.cli
```

## Architecture

```
User query
  │
  ├─> Intent router ──> Agent branch (Function Calling)
  │                          │
  │                          └─> Execute tool → return result
  │
  └─> Retrieval branch
         │
         ├─> Embedding search (ChromaDB)
         ├─> Top-K snippets
         └─> Context + question → DeepSeek Chat → cited answer
```

## Tech stack

| Layer | Choice |
|---|---|
| Language | Python 3.11+ |
| LLM | DeepSeek API (`deepseek-v4-flash`) |
| Embedding | `BAAI/bge-large-zh-v1.5` (local) |
| Vector store | ChromaDB |
| Document parsing | PyMuPDF, markdown, python-docx |
| Agent | Hand-rolled Function Calling loop |
| CLI | rich + typer |

## Project layout

```
deepragent/
├── cli.py         # interactive entry point
├── ingest.py      # document chunking + vector store write
├── retrieve.py    # retrieval module
├── llm.py         # DeepSeek API wrapper
├── agent.py       # Function Calling loop
└── tools.py       # tool definitions
data/              # place your documents here
db/                # ChromaDB persistence (gitignored)
```

## License

MIT
