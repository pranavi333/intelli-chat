# rag.py
# Simple RAG vector store in memory using OpenAI embeddings.
# Stores uploaded text files per user and finds top-k matching passages by cosine similarity.

from typing import List, Dict, Any, Tuple
import numpy as np
import os
import re
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# In-memory store: user_id -> list of docs; each doc: {"id":str,"text":str,"chunks":[(chunk_text, embedding_vector)]}
_VECTOR_STORE: Dict[str, List[Dict[str, Any]]] = {}

# Example chunking function: splits on paragraphs and size limit
def _chunk_text(text: str, max_chars: int = 800) -> List[str]:
    # naive split: paragraphs then sliding window
    paragraphs = [p.strip() for p in re.split(r'\n{1,}', text) if p.strip()]
    chunks = []
    for p in paragraphs:
        if len(p) <= max_chars:
            chunks.append(p)
        else:
            # break longer paragraphs into sliding windows on sentences
            sentences = re.split(r'(?<=[.!?])\s+', p)
            cur = ""
            for s in sentences:
                if len(cur) + len(s) + 1 <= max_chars:
                    cur = (cur + " " + s).strip()
                else:
                    if cur:
                        chunks.append(cur)
                    cur = s
            if cur:
                chunks.append(cur)
    return chunks

def _embed_texts(texts: List[str]) -> List[np.ndarray]:
    # Use OpenAI embeddings API (text-embedding-3-small or whichever available)
    resp = client.embeddings.create(model="text-embedding-3-small", input=texts)
    vectors = [np.array(item.embedding, dtype=np.float32) for item in resp.data]
    return vectors

def add_document(user_id: str, doc_id: str, text: str):
    chunks = _chunk_text(text)
    embeddings = _embed_texts(chunks) if chunks else []
    doc = {
        "id": doc_id,
        "text": text,
        "chunks": [{"text": c, "vec": v} for c, v in zip(chunks, embeddings)]
    }
    _VECTOR_STORE.setdefault(user_id, []).append(doc)

def _cosine_sim(a: np.ndarray, b: np.ndarray) -> float:
    if a is None or b is None:
        return -1.0
    denom = (np.linalg.norm(a) * np.linalg.norm(b))
    if denom == 0:
        return -1.0
    return float(np.dot(a, b) / denom)

def retrieve(user_id: str, query: str, top_k: int = 3) -> List[Tuple[str, float]]:
    """
    Returns list of (chunk_text, score) ordered by descending similarity.
    """
    all_chunks = []
    for doc in _VECTOR_STORE.get(user_id, []):
        for ch in doc["chunks"]:
            all_chunks.append(ch)

    if not all_chunks:
        return []

    q_vec = _embed_texts([query])[0]
    scored = []
    for ch in all_chunks:
        score = _cosine_sim(q_vec, ch["vec"])
        scored.append((ch["text"], score))
    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_k]

def list_documents(user_id: str) -> List[Dict[str, Any]]:
    return [{"id": d["id"], "length": len(d["text"])} for d in _VECTOR_STORE.get(user_id, [])]

def clear_documents(user_id: str):
    _VECTOR_STORE.pop(user_id, None)
