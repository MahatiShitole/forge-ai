"""Forge AI: resume text extraction and comparison. No UI or remote generation."""
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from urllib.parse import urlencode
from zipfile import ZipFile

import faiss
import numpy as np
from docx import Document
from pypdf import PdfReader
from sklearn.metrics.pairwise import cosine_similarity

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
CHUNK = 500
MAX_FILES = 20
MAX_BYTES = 4 * 1024 * 1024
MAX_CHARS = 40000


def encoder():
    """Load the pinned public model or an explicit local copy for offline runs."""
    import os
    from sentence_transformers import SentenceTransformer
    local = os.getenv("FORGE_MODEL_PATH")
    if local:
        return SentenceTransformer(local, local_files_only=True, device="cpu")
    return SentenceTransformer(MODEL, revision=REVISION, device="cpu", trust_remote_code=False)


def extract(name: str, data: bytes) -> str:
    """Read a text PDF, DOCX paragraphs or UTF-8 TXT. Do not store the upload."""
    if len(data) > MAX_BYTES:
        raise ValueError("Use a file of 4 MiB or less.")
    ext = Path(name).suffix.lower()
    stream = BytesIO(data)
    if ext == ".txt":
        content = data.decode("utf-8-sig")
    elif ext == ".docx":
        with ZipFile(stream) as archive:
            if sum(f.file_size for f in archive.infolist()) > 24 * 1024 * 1024:
                raise ValueError("The expanded Word document is too large.")
        stream.seek(0)
        content = " ".join(p.text for p in Document(stream).paragraphs)
    elif ext == ".pdf":
        pdf = PdfReader(stream)
        if pdf.is_encrypted or len(pdf.pages) > 20:
            raise ValueError("Use an unlocked text PDF of at most 20 pages.")
        content = " ".join(p.extract_text() or "" for p in pdf.pages)
    else:
        raise ValueError("Use PDF, DOCX or UTF-8 TXT.")
    content = content.strip()
    if not content or len(content) > MAX_CHARS:
        raise ValueError("Use 1 to 40,000 characters of extractable text. Scans need OCR first.")
    return content


def band(value: float) -> str:
    # Retain the academic cutoffs. Cover the original gap from 0.34 up to 0.35.
    if value >= 0.35:
        return "Higher"
    if value >= 0.20:
        return "Middle"
    return "Lower"


@dataclass(frozen=True)
class Comparison:
    name: str
    mean: float
    scores: tuple[float, ...]
    passage: str
    position: int
    truncated: bool


def compare(model, role: str, documents: list[tuple[str, str]]) -> list[Comparison]:
    """Score every passage; retrieve one example separately. Preserve ties within bands."""
    if not role.strip() or not 1 <= len(documents) <= MAX_FILES:
        raise ValueError("Provide a role and 1 to 20 documents.")
    if any(not t.strip() or len(t) > MAX_CHARS for _, t in documents):
        raise ValueError("Every document needs 1 to 40,000 characters of text.")
    role = role.strip()
    def exceeds_window(text):
        tokens = model.tokenizer(text, truncation=False, verbose=False)["input_ids"]
        return len(tokens) > model.max_seq_length
    if exceeds_window(role):
        raise ValueError("Shorten the role to its core requirements (256 model tokens including special tokens).")
    query = model.encode([role], convert_to_numpy=True, normalize_embeddings=True)
    results = []
    for name, text in documents:
        chunks = [text[i:i+CHUNK] for i in range(0, len(text), CHUNK)]
        vectors = model.encode(chunks, convert_to_numpy=True, normalize_embeddings=True)
        scores = cosine_similarity(query, vectors)[0]
        # Unit vectors: smallest squared L2 distance gives the largest cosine.
        index = faiss.IndexFlatL2(vectors.shape[1])
        index.add(vectors)
        _, hits = index.search(query, 1)
        pos = int(hits[0, 0])
        results.append(Comparison(name, float(np.mean(scores)), tuple(map(float, scores)),
                                  chunks[pos], pos + 1, any(map(exceeds_window, chunks))))
    return sorted(results, key=lambda r: ("Higher", "Middle", "Lower").index(band(r.mean)))


def search_link(role: str) -> str:
    query = urlencode({"keywords": role.strip().splitlines()[0], "location": "India"})
    return "https://www.linkedin.com/jobs/search?" + query
