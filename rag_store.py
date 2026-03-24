from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import json
import joblib
import numpy as np

DATA_DIR = Path(__file__).parent / "data"

@dataclass
class RagHit:
    chunk_id: str
    score: float
    text: str
    meta: dict

class RagStore:
    """Local retrieval over chunked textbook text.

    Uses TF‑IDF (scikit-learn) for simplicity. Replace later with embeddings + vector DB.
    """

    def __init__(self):
        self.vectorizer = joblib.load(DATA_DIR / "tfidf.joblib")
        self.matrix = joblib.load(DATA_DIR / "matrix.joblib")
        self.meta = json.loads((DATA_DIR / "meta.json").read_text(encoding="utf-8"))

        self.chunks = {}
        with (DATA_DIR / "chunks.jsonl").open("r", encoding="utf-8") as f:
            for line in f:
                obj = json.loads(line)
                self.chunks[obj["chunk_id"]] = obj

    def search(self, query: str, top_k: int = 5) -> list[RagHit]:
        qv = self.vectorizer.transform([query])
        scores = (self.matrix @ qv.T).toarray().ravel()
        if scores.size == 0:
            return []
        idx = np.argsort(-scores)[:top_k]
        hits: list[RagHit] = []
        for i in idx:
            score = float(scores[i])
            if score <= 0:
                continue
            chunk_id = self.meta["row_to_chunk_id"][str(int(i))]
            c = self.chunks[chunk_id]
            hits.append(RagHit(chunk_id=chunk_id, score=score, text=c["text"], meta=c["meta"]))
        return hits
