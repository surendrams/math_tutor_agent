from __future__ import annotations
from pathlib import Path
import json
import re
import joblib
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer

DATA_DIR = Path(__file__).parent / "data"
PDF_PATH = DATA_DIR / "gr11.pdf"

def normalize(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text

def chunk_text(text: str, max_chars: int = 900) -> list[str]:
    # Simple chunking: split by paragraph-like boundaries then pack.
    # Upgrade later to section-aware chunking using headings.
    paras = [p.strip() for p in re.split(r"\n+", text) if p.strip()]
    chunks = []
    buff = ""
    for p in paras:
        if len(buff) + len(p) + 1 <= max_chars:
            buff = (buff + " " + p).strip()
        else:
            if buff:
                chunks.append(buff)
            buff = p
    if buff:
        chunks.append(buff)
    return chunks

def main():
    if not PDF_PATH.exists():
        raise FileNotFoundError(f"Missing PDF at {PDF_PATH}. Place your textbook PDF there.")

    reader = PdfReader(str(PDF_PATH))
    out_chunks = []
    row_to_chunk_id = {}

    row = 0
    for pageno, page in enumerate(reader.pages):
        raw = page.extract_text() or ""
        raw = normalize(raw)
        if not raw:
            continue
        for ci, chunk in enumerate(chunk_text(raw)):
            chunk_id = f"p{pageno}_c{ci}"
            out_chunks.append({
                "chunk_id": chunk_id,
                "text": chunk,
                "meta": {"pageno": pageno, "chunk_index": ci}
            })
            row_to_chunk_id[row] = chunk_id
            row += 1

    (DATA_DIR / "chunks.jsonl").write_text(
        "\n".join(json.dumps(x, ensure_ascii=False) for x in out_chunks),
        encoding="utf-8"
    )

    corpus = [x["text"] for x in out_chunks]
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=50000)
    matrix = vectorizer.fit_transform(corpus)

    joblib.dump(vectorizer, DATA_DIR / "tfidf.joblib")
    joblib.dump(matrix, DATA_DIR / "matrix.joblib")

    (DATA_DIR / "meta.json").write_text(
        json.dumps({"row_to_chunk_id": {str(k): v for k, v in row_to_chunk_id.items()}}, indent=2),
        encoding="utf-8"
    )

    print(f"Built RAG index: {len(out_chunks)} chunks from {len(reader.pages)} pages.")

if __name__ == "__main__":
    main()
