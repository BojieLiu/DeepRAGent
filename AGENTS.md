# DeepRAGent — AGENTS.md

## Project purpose

Minimal RAG + Agent prototype powered by DeepSeek (`deepseek-v4-flash`). Local document ingestion, vector retrieval, and a lightweight Function Calling agent loop.

## Entrypoints

- CLI: `python -m deepragent.cli` or `typer` commands via `deepragent [command]`
- `deepragent/cli.py` — three commands: `ingest`, `ask`, `chat`
- `deepragent/ingest.py` — document chunking + ChromaDB write
- `deepragent/retrieve.py` — embedding search + context assembly
- `deepragent/agent.py` — Function Calling agent loop
- `deepragent/llm.py` — OpenAI-compatible DeepSeek client wrapper

## Key dependencies

- `openai` (DeepSeek API, OpenAI-compatible)
- `chromadb` (persistent vector store in `db/`)
- `sentence-transformers` (`BAAI/bge-large-zh-v1.5` for embeddings)
- `PyMuPDF`, `python-docx` (document parsing)

## Commands

```bash
# Ingest all docs from data/ into vector store
python -m deepragent.cli ingest

# One-shot query against knowledge base
python -m deepragent.cli ask "你的问题"

# Interactive chat mode (auto-retrieve + agent)
python -m deepragent.cli chat
```

## Setup

```bash
pip install -e .
cp .env.example .env   # fill in DEEPSEEK_API_KEY
```

`.env` is gitignored. The API key file at `E:\agent_workspace\deepseek_api_key.txt.txt` is pre-configured.

## Project layout

```
deepragent/          # main package
data/                # place documents here
db/                  # ChromaDB persistence (gitignored)
```

## Conventions

- Embedding model is `BAAI/bge-large-zh-v1.5` — first run will download ~2GB
- Chunk size: 500 chars, overlap 50
- Top-K retrieval: 3
- Tool definitions live in `tools.py`; add new tools by extending both `TOOL_DEFINITIONS` and `execute_tool()`
- `ingest_all()` auto-discovers `.md/.txt/.pdf/.docx` in `data/`
