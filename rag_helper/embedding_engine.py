import numpy as np

from rag_helper.config import HF_CACHE

HF_REGISTRY = [
    {"id": "sentence-transformers/all-MiniLM-L6-v2", "dims": 384, "note": "Fast and light; good general-purpose quality."},
    {"id": "sentence-transformers/all-MiniLM-L12-v2", "dims": 384, "note": "Larger MiniLM variant; better quality than L6."},
    {"id": "sentence-transformers/paraphrase-MiniLM-L6-v2", "dims": 384, "note": "Good for similarity and paraphrasing tasks."},
    {"id": "sentence-transformers/all-distilroberta-v1", "dims": 768, "note": "Higher quality; slower than MiniLM."},
    {"id": "sentence-transformers/multi-qa-MiniLM-L6-cos-v1", "dims": 384, "note": "Tuned for question-answering retrieval."},
]

QUERY_PREFIXES = {}


def model_info(model_id: str) -> dict | None:
    for entry in HF_REGISTRY:
        if entry["id"] == model_id:
            return entry
    return None


class Embedder:
    def __init__(self, model_id: str, api_key: str = ""):
        self.provider = "HuggingFace"
        self.model_id = model_id
        info = model_info(model_id)
        self.dims = info["dims"] if info else 384
        self._model = None

    def _ensure_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_id, cache_folder=str(HF_CACHE))

    def embed_texts(self, texts: list[str]) -> np.ndarray:
        texts = list(texts)
        self._ensure_model()
        return self._model.encode(texts, normalize_embeddings=True, batch_size=32).astype(np.float32)

    def embed_query(self, text: str) -> np.ndarray:
        prefix = QUERY_PREFIXES.get(self.model_id, "")
        return self.embed_texts([prefix + text])[0]
