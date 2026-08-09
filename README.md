# RAG AI Helper

A Streamlit app that builds a **Retrieval-Augmented Generation (RAG)** knowledge assistant with
**live document management** and **performance benchmarking**.

RAG grounds LLM answers in real external data: documents are chunked, embedded and stored in a
vector DB; on every question the top-k most similar chunks are retrieved and injected into the
LLM prompt, so answers cite your actual documents instead of relying on model memory.

## Features

- **Document ingestion** — upload PDF, TXT, DOCX files or index a website URL.
- **Dynamic data sources** — add files at any time; delete files at any time, removing their
  vectors from the vector DB (not just the UI) so stale content is never retrieved.
- **Embeddings** — HuggingFace sentence-transformers (free, local), multiple selectable models.
- **Vector DB** — Chroma (live per-source deletion). Each embedding model keeps its own store.
- **LLM backend** — Groq with selectable models.
- **Knowledge base** — every query + answer + metrics stored in SQLite, browsable and
  exportable to CSV.
- **Performance monitoring** — per-query retrieval scores, latency breakdown
  (embedding / retrieval / generation) and an answer faithfulness (hallucination proxy),
  plus a dashboard with before/after comparisons across dataset versions and embedding models.

## Quickstart

Python 3.10 - 3.12 recommended (chromadb compatibility).

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
copy .env.example .env          # then fill in your API keys
streamlit run app.py
```

Open http://localhost:8501.

- **No keys needed to start**: HuggingFace embeddings run locally for free.
- To enable chat, enter a **Groq** key (console.groq.com) in the sidebar or `.env`.

## Usage

1. **Data Sources** — upload files (or paste a URL) and click *Index*. Files appear in the
   *Active documents* table. Select sources and click *Delete* to remove them from the vector
   DB; use *Clear entire vector store* to reset.
2. **Chat** — ask questions about your documents and get grounded answers.
3. **Knowledge Base** — browse all stored queries/answers with timestamps, export to CSV,
   clear history.
4. **Performance Dashboard** — KPIs, latency chart, retrieval/faithfulness chart, metrics
   grouped by dataset version (before/after file changes) and the add/delete event log.

## Deploy to Streamlit Community Cloud

1. Push this project to a GitHub repository.
2. Go to https://share.streamlit.io (or the Deploy tab in Streamlit) and choose the repo.
3. Set **Main file path** to `app.py`.
4. In **Advanced settings → Secrets**, add your Groq key:
   ```toml
   GROQ_API_KEY = "gsk_..."
   ```
5. Deploy.

Notes:

- On the cloud the local `data/` folder is ephemeral: uploaded documents, vectors and the
  SQLite history reset between sessions, and the embedding model re-downloads on first run.
  It is the free tier that is used here; production deployments would add persistent storage
  (e.g. object storage or a hosted vector DB).
- The app reads the API key from `.env`, the sidebar, or Streamlit secrets in that order.

## Project structure

```
app.py                    Streamlit UI (chat, data sources, KB, dashboard)
rag_helper/
  config.py               Paths (data/, uploads/, vector stores, SQLite DB)
  document_loader.py      PDF / DOCX / TXT / URL text extraction
  embedding_engine.py     HuggingFace embedding models
  vector_store.py         ChromaStore with per-source delete
  data_source_manager.py  Add / delete / list / clear documents, dataset versions
  llm_engine.py           Groq chat client
  rag_pipeline.py         Retrieve -> prompt -> generate, latency + quality logging
  performance_monitor.py  Faithfulness score, KPI summaries
  knowledge_base.py       SQLite storage for queries + events
  theme.py                Custom UI theme (fonts, colors, animations)
```

## Troubleshooting

- **First run is slow** — the embedding model downloads to `data/models/` (one time).
- **chromadb errors** — use Python 3.10-3.12; on Windows ensure you did not enable
  `PYTHONUTF8` (chroma's sqlite wrapper can conflict).
- **Scanned PDFs** — pypdf cannot OCR images; use text-based PDFs.
