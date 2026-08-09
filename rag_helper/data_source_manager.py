import json
from pathlib import Path

from rag_helper import knowledge_base as kb
from rag_helper.config import UPLOAD_DIR
from rag_helper.document_loader import load_bytes, load_url, url_source_name
from rag_helper.utils import chunk_text, stable_id


class DataSourceManager:
    def __init__(self, embedder, store, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.embedder = embedder
        self.store = store
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def _doc_id(self, source: str, text: str) -> str:
        return stable_id(f"{source}|{stable_id(text)}")

    def _ingest(self, source: str, text: str) -> dict:
        text = text.strip()
        if not text:
            raise ValueError(f"No readable text extracted from {source}.")
        chunks = chunk_text(text, self.chunk_size, self.chunk_overlap)
        if not chunks:
            raise ValueError(f"Text too short to chunk from {source}.")
        doc_id = self._doc_id(source, text)
        ids = [f"{doc_id}#{i}" for i in range(len(chunks))]
        metadatas = [
            {"source": source, "chunk": i, "doc_id": doc_id} for i in range(len(chunks))
        ]
        embeddings = self.embedder.embed_texts(chunks)
        self.store.add_documents(ids, chunks, metadatas, embeddings)
        version = self.version()
        kb.add_event(
            "add",
            source,
            details=json.dumps({"chunks": len(chunks), "chars": len(text)}),
            version=version,
        )
        return {"source": source, "chunks": len(chunks), "chars": len(text)}

    def ingest_file(self, filename: str, data: bytes) -> dict:
        path = Path(UPLOAD_DIR) / filename
        path.write_bytes(data)
        try:
            text = load_bytes(filename, data)
            return self._ingest(filename, text)
        except Exception as exc:
            if path.exists():
                path.unlink()
            kb.add_event(
                "add_failed",
                filename,
                details=json.dumps({"error": str(exc)}),
                version=self.version(),
            )
            raise

    def ingest_url(self, url: str) -> dict:
        text = load_url(url)
        return self._ingest(url_source_name(url), text)

    def delete(self, source: str) -> int:
        removed = self.store.delete_source(source)
        path = Path(UPLOAD_DIR) / source
        if path.exists():
            path.unlink()
        kb.add_event(
            "delete",
            source,
            details=json.dumps({"chunks_removed": removed}),
            version=self.version(),
        )
        return removed

    def active_sources(self) -> list[dict]:
        counts = self.store.counts()
        return [{"source": s, "chunks": counts[s]} for s in sorted(counts)]

    def version(self) -> str:
        sources = self.store.list_sources()
        return stable_id("|".join(sorted(sources)))[:8]

    def clear_all(self) -> int:
        removed = self.store.count()
        self.store.clear()
        kb.add_event(
            "clear",
            "all",
            details=json.dumps({"chunks_removed": removed}),
            version="empty",
        )
        return removed
