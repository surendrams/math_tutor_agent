# Math Tutor (RAG + KG) — Google ADK sample (Quadratics)

This sample demonstrates a simple **Google ADK** agent that uses:
- **Mini Knowledge Graph (KG)** for concept routing + misconception detection
- **Local RAG** over the provided `gr11.pdf` (Quadratics / discriminant focus)

It is intentionally minimal and uses **TF‑IDF** for retrieval (fast, local). You can later swap the `rag_search` tool to use embeddings + a vector DB.

## 1) Setup

```bash
uv venv
source .venv/bin/activate
uv sync
```

Create `.env`:

```bash
cp .env.example .env
# edit .env and set GOOGLE_API_KEY
```

## 2) Build the local RAG index

Make sure the textbook exists at `data/gr11.pdf` (included in this zip if you provided it).

```bash
python ingest.py
```

This creates:
- `data/chunks.jsonl`
- `data/tfidf.joblib`
- `data/matrix.joblib`
- `data/meta.json`

## 3) Run the agent (CLI)

From the folder *above* this project (or from this folder, depending on your ADK install), run:

```bash
adk run .
```

## 4) Run the ADK dev UI

```bash
adk web
```

Then select this agent from the UI.

## Try these prompts

1) RAG-only (explain):
- "Explain what the discriminant tells you about the roots."

2) KG -> RAG (misconception):
- "The discriminant is negative, so there is one solution."

3) KG-first (vague confusion):
- "I don't understand quadratics."
