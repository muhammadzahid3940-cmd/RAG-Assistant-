import json
from collections import Counter
from pathlib import Path

import numpy as np

from rag_helper.config import CHROMA_DIR


class ChromaStore:
    name = "Chroma"

    def __init__(self, dir_path: Path, dim: int = 0):
        import chromadb
        from chromadb.config import Settings

        self.dir = Path(dir_path)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(
            path=str(self.dir), settings=Settings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name="rag_kb", metadata={"hnsw:space": "cosine"}
        )

    def add_documents(self, ids, texts, metadatas, embeddings):
        if not ids:
            return
        self.collection.upsert(
            ids=ids,
            embeddings=np.asarray(embeddings, dtype=np.float32).tolist(),
            documents=texts,
            metadatas=metadatas,
        )

    def search(self, query_vec, k):
        n = self.collection.count()
        if n == 0:
            return []
        res = self.collection.query(
            query_embeddings=[np.asarray(query_vec, dtype=np.float32).tolist()],
            n_results=min(k, n),
            include=["documents", "metadatas", "distances"],
        )
        ids = res.get("ids", [[]])[0]
        docs = res.get("documents", [[]])[0] or []
        metas = res.get("metadatas", [[]])[0] or []
        dists = res.get("distances", [[]])[0] or []
        out = []
        for cid, doc, meta, dist in zip(ids, docs, metas, dists):
            out.append(
                {
                    "id": cid,
                    "text": doc,
                    "metadata": meta or {},
                    "score": max(0.0, 1.0 - float(dist)),
                }
            )
        return out

    def delete_source(self, source: str) -> int:
        before = self.collection.count()
        self.collection.delete(where={"source": source})
        return before - self.collection.count()

    def list_sources(self) -> list[str]:
        res = self.collection.get(include=["metadatas"])
        metas = res.get("metadatas") or []
        return sorted({m.get("source") for m in metas if m})

    def counts(self) -> Counter:
        res = self.collection.get(include=["metadatas"])
        metas = res.get("metadatas") or []
        return Counter(m.get("source") for m in metas if m)

    def count(self) -> int:
        return self.collection.count()

    def clear(self):
        self.client.delete_collection(name="rag_kb")
        self.collection = self.client.get_or_create_collection(
            name="rag_kb", metadata={"hnsw:space": "cosine"}
        )


def create_store(model_slug: str, dim: int):
    return ChromaStore(CHROMA_DIR / model_slug, dim)
