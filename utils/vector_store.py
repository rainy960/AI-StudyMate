import math
import re
from collections import Counter
import numpy as np

try:
    import faiss
except ImportError:  # pragma: no cover
    faiss = None

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "he",
    "in", "is", "it", "its", "of", "on", "that", "the", "to", "was", "were",
    "will", "with", "this", "these", "those", "or", "not", "can", "but", "if",
    "into", "about", "what", "which", "who", "how", "when", "where", "why",
    "your", "you", "we", "they", "their", "our", "all", "also", "have", "had",
    "explain", "tell", "give", "me", "please", "define", "describe", "pdf",
}


def tokenize(text: str) -> list[str]:
    """Tokenize text into lowercase alphanumeric terms excluding stopwords."""
    tokens = re.findall(r"[a-zA-Z0-9_]{2,}", text.lower())
    return [t for t in tokens if t not in STOPWORDS]


def chunk_pages(
    pages: list[dict],
    filename: str = "document.pdf",
    chunk_size: int = 450,
    overlap: int = 90,
) -> list[dict]:
    """Split extracted PDF pages into overlapping chunks with filename and page metadata."""
    chunks: list[dict] = []
    chunk_id = 0

    for page_data in pages:
        page_num = page_data["page"]
        text = re.sub(r"\s+", " ", page_data.get("text", "")).strip()
        if not text:
            continue

        topic_words = [w.title() for w in tokenize(text)[:3]]
        topic = " ".join(topic_words) if topic_words else f"Page {page_num}"

        start = 0
        while start < len(text):
            end = min(len(text), start + chunk_size)
            if end < len(text):
                space_pos = text.rfind(" ", start + chunk_size // 2, end)
                if space_pos > start:
                    end = space_pos

            chunk_text = text[start:end].strip()
            if len(chunk_text) >= 20:
                chunk_id += 1
                chunks.append(
                    {
                        "chunk_id": chunk_id,
                        "filename": filename,
                        "page": page_num,
                        "topic": topic,
                        "text": chunk_text,
                        "tokens": tokenize(chunk_text),
                    }
                )
            if end >= len(text):
                break
            start = max(start + 1, end - overlap)

    return chunks


class LocalVectorStore:
    """
    FAISS-backed vector store supporting both dense LLM embeddings (optional)
    and offline TF-IDF vectors (default).
    """

    def __init__(self, chunks: list[dict], dense_matrix: np.ndarray | None = None):
        self.chunks = chunks
        self.vocab: dict[str, int] = {}
        self.idf: np.ndarray = np.zeros(0, dtype=np.float32)
        self.matrix: np.ndarray = np.zeros((0, 0), dtype=np.float32)
        self.index = None
        self.is_dense = dense_matrix is not None

        if dense_matrix is not None and dense_matrix.size > 0:
            self.matrix = self._normalize_rows(dense_matrix.astype(np.float32))
            self._build_faiss_index()
        else:
            self._build_tfidf_index()

    @staticmethod
    def _normalize_rows(mat: np.ndarray) -> np.ndarray:
        norms = np.linalg.norm(mat, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return (mat / norms).astype(np.float32)

    def _build_faiss_index(self) -> None:
        if faiss is not None and self.matrix.size > 0:
            dim = self.matrix.shape[1]
            index = faiss.IndexFlatIP(dim)
            index.add(np.ascontiguousarray(self.matrix, dtype=np.float32))
            self.index = index

    def _build_tfidf_index(self) -> None:
        docs = [c["tokens"] for c in self.chunks]
        n_docs = len(docs)
        if n_docs == 0:
            return

        df: Counter[str] = Counter()
        for tokens in docs:
            df.update(set(tokens))

        self.vocab = {term: idx for idx, term in enumerate(df.keys())}
        n_terms = len(self.vocab)
        if n_terms == 0:
            return

        self.idf = np.array(
            [math.log((n_docs + 1) / (df[term] + 1)) + 1.0 for term in self.vocab],
            dtype=np.float32,
        )
        mat = np.zeros((n_docs, n_terms), dtype=np.float32)

        for row_idx, tokens in enumerate(docs):
            counts = Counter(tokens)
            total = max(1, len(tokens))
            for term, cnt in counts.items():
                col_idx = self.vocab[term]
                mat[row_idx, col_idx] = (cnt / total) * self.idf[col_idx]

        self.matrix = self._normalize_rows(mat)
        self._build_faiss_index()

    def search(
        self,
        query: str,
        top_k: int = 5,
        min_score: float = 0.06,
        query_vector: np.ndarray | None = None,
    ) -> list[dict]:
        """Return top-k matching chunks using FAISS inner-product (cosine) search."""
        if self.matrix.size == 0:
            return []

        if self.is_dense and query_vector is not None:
            q_vec = self._normalize_rows(query_vector.reshape(1, -1).astype(np.float32))
            q_tokens = tokenize(query)
        else:
            q_tokens = tokenize(query)
            if not q_tokens:
                return []
            vec = np.zeros((1, len(self.vocab)), dtype=np.float32)
            q_counts = Counter(q_tokens)
            for term, cnt in q_counts.items():
                if term in self.vocab:
                    idx = self.vocab[term]
                    vec[0, idx] = (cnt / len(q_tokens)) * self.idf[idx]
            if np.linalg.norm(vec) == 0:
                return []
            q_vec = self._normalize_rows(vec)

        k = min(len(self.chunks), max(top_k * 2, top_k))
        if self.index is not None:
            raw_scores, raw_indices = self.index.search(np.ascontiguousarray(q_vec, dtype=np.float32), k)
            candidate_pairs = [
                (int(idx), float(score))
                for idx, score in zip(raw_indices[0], raw_scores[0])
                if idx >= 0
            ]
        else:
            scores_arr = (self.matrix @ q_vec.T).ravel()
            top_idx = np.argsort(scores_arr)[::-1][:k]
            candidate_pairs = [(int(i), float(scores_arr[int(i)])) for i in top_idx]

        phrase = " ".join(q_tokens)
        rescored: list[tuple[int, float]] = []
        for idx, score in candidate_pairs:
            if len(q_tokens) >= 2 and phrase in self.chunks[idx]["text"].lower():
                score += 0.25
            rescored.append((idx, score))

        rescored.sort(key=lambda pair: pair[1], reverse=True)
        results: list[dict] = []
        for idx, score in rescored:
            if score < min_score:
                break
            results.append({**self.chunks[idx], "score": score})
            if len(results) >= top_k:
                break

        return results
