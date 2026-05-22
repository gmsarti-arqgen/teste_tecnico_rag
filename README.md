# RAG Agent

Bare-minimum RAG agent built with LangGraph, OpenAI, ChromaDB, and Streamlit.

## Stack

- **LangGraph** — ReAct agent loop (`create_react_agent`)
- **OpenAI** — `gpt-4o-mini` for reasoning, `text-embedding-3-small` for embeddings
- **ChromaDB** — local vector store (persisted to `chroma_db/`)
- **Streamlit** — chat UI

## Setup

```bash
cp .env.example .env   # add your OPENAI_API_KEY
uv sync
```

`.env` file:

```
OPENAI_API_KEY=sk-...
```

## Run

```bash
uv run streamlit run app.py
```

The vector store is built on first run and persisted to `chroma_db/`. Delete that directory to force a rebuild.

## Knowledge base

Drop `.txt` files into `docs/` before the first run (or after deleting `chroma_db/`).
