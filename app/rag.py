import json
import os
import re
from typing import List, Dict, Any

import numpy as np

from .config import settings


def chunk_text(text: str, max_chars: int = 800, overlap: int = 100) -> List[str]:
    """
    Simple character-based chunking with overlap.
    Not the most sophisticated but works for this project.
    Could improve by splitting on sentences/paragraphs instead.
    """
    chunks: List[str] = []
    start = 0
    length = len(text)

    while start < length:
        end = min(start + max_chars, length)
        chunk = text[start:end]
        chunks.append(chunk.strip())
        start = end - overlap
        if start < 0:
            start = 0
        if start >= length:
            break

    # Filter out empty chunks
    return [c for c in chunks if c]


def load_docs(doc_dir: str) -> List[Dict[str, Any]]:
    """
    Load all .txt and .md files under doc_dir into a list of {source, text}.
    """
    docs: List[Dict[str, Any]] = []
    for root, _, files in os.walk(doc_dir):
        for filename in files:
            if not filename.lower().endswith((".txt", ".md")):
                continue
            path = os.path.join(root, filename)
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
            docs.append({"source": os.path.relpath(path, doc_dir), "text": text})
    return docs


# -------- Local embedding (no OpenAI) --------

def tokenize(text: str) -> List[str]:
    return re.findall(r"\w+", text.lower())


def embed_local(text: str, dim: int = 256) -> np.ndarray:
    """
    Simple hashed bag-of-words vector:
    - Tokenize text
    - Hash each token into a fixed-size vector
    - L2-normalize
    """
    vec = np.zeros(dim, dtype=float)
    for tok in tokenize(text):
        idx = hash(tok) % dim
        vec[idx] += 1.0
    norm = np.linalg.norm(vec)
    if norm > 0:
        vec = vec / norm
    return vec


def embed_texts_local(texts: List[str], dim: int = 256) -> List[List[float]]:
    return [embed_local(t, dim).tolist() for t in texts]


def build_and_save_index(doc_dir: str, index_path: str) -> None:
    """
    Build a simple JSON index of chunks + local embeddings from docs in doc_dir.
    This version does NOT call OpenAI, so it's lightweight and offline.
    """
    docs = load_docs(doc_dir)
    records: List[Dict[str, Any]] = []
    dim = 256  # fixed embedding dimension

    for doc in docs:
        chunks = chunk_text(doc["text"])
        if not chunks:
            continue

        embeddings = embed_texts_local(chunks, dim=dim)

        for idx, (chunk, emb) in enumerate(zip(chunks, embeddings)):
            records.append(
                {
                    "id": f"{doc['source']}::chunk_{idx}",
                    "source": doc["source"],
                    "text": chunk,
                    "embedding": emb,
                }
            )

    os.makedirs(os.path.dirname(index_path), exist_ok=True)
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(records, f)


def load_index(index_path: str) -> List[Dict[str, Any]]:
    """
    Load the JSON index created by build_and_save_index.
    """
    if not os.path.exists(index_path):
        raise FileNotFoundError(
            f"Index file not found at {index_path}. "
            "Run `python -m scripts.build_index` first."
        )
    with open(index_path, "r", encoding="utf-8") as f:
        return json.load(f)


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """
    Cosine similarity between two vectors.
    """
    denom = float(np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def retrieve_top_k(
    index: List[Dict[str, Any]],
    query: str,
    k: int = 5,
) -> List[Dict[str, Any]]:
    """
    Given a text query, embed it locally, compute similarity vs. all indexed chunks,
    and return the top-k records.
    """
    if not index:
        return []

    # Use the same dimension as the first record
    dim = len(index[0].get("embedding", [])) or 256
    query_emb = embed_local(query, dim=dim)

    scored = []
    for record in index:
        emb_list = record.get("embedding", [])
        if not emb_list:
            continue
        emb = np.array(emb_list, dtype=float)
        score = cosine_similarity(query_emb, emb)
        scored.append((score, record))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = [rec for score, rec in scored[:k]]
    return top
