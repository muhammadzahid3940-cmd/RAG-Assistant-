from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
VECTOR_DIR = DATA_DIR / "vectors"
CHROMA_DIR = VECTOR_DIR / "chroma"
HF_CACHE = DATA_DIR / "models"
KB_DB = DATA_DIR / "rag_kb.db"

for _dir in (DATA_DIR, UPLOAD_DIR, VECTOR_DIR, CHROMA_DIR, HF_CACHE):
    _dir.mkdir(parents=True, exist_ok=True)
