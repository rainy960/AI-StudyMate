import hashlib
from pathlib import Path
from typing import Any
import streamlit as st

CHROMA_PATH = Path(__file__).resolve().parent.parent / "chroma_db"
COLLECTION_NAME = "ai_studymate_chunks"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"


@st.cache_resource(show_spinner=False)
def get_embedding_model() -> Any:
    """Load and cache the SentenceTransformer all-MiniLM-L6-v2 model once."""
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(EMBEDDING_MODEL_NAME)


@st.cache_resource(show_spinner=False)
def _get_chroma_client() -> Any:
    """Return a cached persistent ChromaDB client rooted at ./chroma_db."""
    import chromadb

    CHROMA_PATH.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(CHROMA_PATH))


@st.cache_resource(show_spinner=False)
def _get_collection() -> Any:
    client = _get_chroma_client()
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


@st.cache_data(show_spinner=False, max_entries=128)
def _embed_query(query: str) -> list[float]:
    model = get_embedding_model()
    return model.encode([query], normalize_embeddings=True).tolist()[0]


def make_doc_id(pdf_bytes: bytes) -> str:
    """Compute a deterministic SHA-256 hash ID for raw PDF bytes."""
    return hashlib.sha256(pdf_bytes).hexdigest()


def build_index(chunks: list[dict], doc_id: str) -> bool:
    """
    Embed and store chunks for doc_id in persistent ./chroma_db with cosine distance.
    Skips indexing if chunks for doc_id are already present.
    Returns True if newly indexed, False if skipped.
    """
    if not chunks:
        return False

    collection = _get_collection()
    existing = collection.get(where={"doc_id": doc_id}, limit=1)
    if existing and existing.get("ids"):
        return False

    model = get_embedding_model()
    texts = [c["text"] for c in chunks]
    embeddings = model.encode(texts, normalize_embeddings=True).tolist()

    ids = [f"{doc_id}::p{c['page']}::c{i}" for i, c in enumerate(chunks, start=1)]
    metadatas = [
        {
            "doc_id": doc_id,
            "filename": c.get("source") or c.get("filename", "document.pdf"),
            "page": int(c["page"]),
        }
        for c in chunks
    ]

    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )
    return True


def search(query: str, doc_id: str, k: int = 4) -> list[dict]:
    """
    Search chunks belonging only to doc_id and return
    [{"text": str, "page": int, "distance": float}].
    """
    if not query.strip():
        return []

    collection = _get_collection()
    existing = collection.get(where={"doc_id": doc_id})
    total_for_doc = len(existing.get("ids") or [])
    if total_for_doc == 0:
        return []

    query_vec = [_embed_query(query)]

    result = collection.query(
        query_embeddings=query_vec,
        n_results=min(k, total_for_doc),
        where={"doc_id": doc_id},
        include=["documents", "metadatas", "distances"],
    )

    docs = (result.get("documents") or [[]])[0]
    metas = (result.get("metadatas") or [[]])[0]
    dists = (result.get("distances") or [[]])[0]

    hits_by_key: dict[tuple[int, str], dict] = {}
    for text, meta, dist in zip(docs, metas, dists):
        page_num = int(meta.get("page", 1))
        hits_by_key[(page_num, text)] = {
            "text": text,
            "page": page_num,
            "filename": meta.get("filename", "document.pdf"),
            "distance": float(dist),
        }

    # Hybrid keyword boost: ensure exact keyword/short queries (e.g. "tracker", "http") match
    q_terms = [t for t in query.lower().split() if len(t) >= 2]
    if q_terms:
        all_docs = existing.get("documents") or []
        all_metas = existing.get("metadatas") or []
        for text, meta in zip(all_docs, all_metas):
            low = text.lower()
            matched = sum(1 for t in q_terms if t in low)
            if matched > 0:
                page_num = int(meta.get("page", 1))
                kw_dist = max(0.05, 0.35 - 0.1 * matched)
                key = (page_num, text)
                if key not in hits_by_key or kw_dist < hits_by_key[key]["distance"]:
                    hits_by_key[key] = {
                        "text": text,
                        "page": page_num,
                        "filename": meta.get("filename", "document.pdf"),
                        "distance": kw_dist,
                    }

    hits = sorted(hits_by_key.values(), key=lambda h: h["distance"])
    return hits[:k]


__all__ = [
    "get_embedding_model",
    "make_doc_id",
    "build_index",
    "search",
]
