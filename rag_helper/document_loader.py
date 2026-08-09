import io
import re
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

_MAX_URL_CHARS = 300_000


def load_bytes(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(data))
        parts = []
        for page in reader.pages:
            try:
                parts.append(page.extract_text() or "")
            except Exception:
                parts.append("")
        return re.sub(r"[ \t]+", " ", "\n".join(parts))
    if name.endswith(".docx"):
        import docx

        doc = docx.Document(io.BytesIO(data))
        parts = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text for cell in row.cells))
        return "\n".join(parts)
    if name.endswith(".txt"):
        for enc in ("utf-8", "cp1252", "latin-1"):
            try:
                return data.decode(enc)
            except UnicodeDecodeError:
                continue
        return data.decode("utf-8", errors="replace")
    raise ValueError(f"Unsupported file type: {filename}")


def load_url(url: str) -> str:
    headers = {"User-Agent": "Mozilla/5.0 (compatible; RAG-AI-Helper)"}
    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form", "button"]):
        tag.decompose()
    text = re.sub(r"\s+", " ", soup.get_text(" ", strip=True))
    return text[:_MAX_URL_CHARS]


def url_source_name(url: str) -> str:
    parsed = urlparse(url)
    host = (parsed.netloc or "url").replace("www.", "")
    path = parsed.path.strip("/").replace("/", "_")[:40]
    return f"{host}/{path}" if path else host
