# RAG Agent

Agente RAG bare-minimum com interface de chat, construído com LangGraph, OpenAI e Streamlit.

## Stack

- **LangGraph** — loop ReAct via `create_react_agent`; o agente decide quando buscar no knowledge base antes de responder
- **OpenAI** — `gpt-4o-mini` para geração, `text-embedding-3-small` para embeddings
- **LangChain InMemoryVectorStore** — vector store em memória; reconstruído a cada inicialização
- **Streamlit** — interface de chat com sidebar para upload de documentos

## Setup

```bash
cp .env.example .env  # preencha com sua OPENAI_API_KEY
uv sync
```

`.env`:

```
OPENAI_API_KEY=sk-...
```

## Executar

```bash
uv run streamlit run app.py
```

Acesse `http://localhost:8501` no navegador.

## Knowledge base

Os arquivos `.txt` em `docs/` são indexados automaticamente na inicialização.

Para adicionar documentos em tempo de execução, use o upload na sidebar — aceita `.txt` e `.md`.
