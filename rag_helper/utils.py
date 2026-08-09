import hashlib
import re


def stable_id(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def slugify(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]", "_", name)


def chunk_text(text: str, chunk_size: int = 1000, chunk_overlap: int = 200) -> list[str]:
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []
    if len(text) <= chunk_size:
        return [text]
    chunks = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + chunk_size, n)
        if end < n:
            window = text[start + chunk_size // 2 : end]
            pos = window.rfind(". ")
            if pos > 0:
                end = start + chunk_size // 2 + pos + 2
        piece = text[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= n:
            break
        start = max(end - chunk_overlap, start + chunk_size // 2)
        if start >= n:
            break
    return chunks
