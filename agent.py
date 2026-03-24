from __future__ import annotations
from typing import Any, Dict, List, Optional

from google.adk.agents import Agent

from .kg_data import KG
from .rag_store import RagStore

_RAG: Optional[RagStore] = None

def _rag() -> RagStore:
    global _RAG
    if _RAG is None:
        _RAG = RagStore()
    return _RAG

def kg_resolve_concepts(text: str) -> dict:
    """Resolve a student's message to likely curriculum concepts.

    Use this when:
    - the question is vague ("I'm stuck", "I don't understand")
    - you suspect a wrong answer or misconception
    - you need to route to the right diagnostic probes

    Returns:
      concepts: up to 3 concepts with confidence
      needs_clarification: bool
      suggested_probes: 0-2 short clarifying questions (when needed)
    """
    t = (text or "").lower()
    matches = []
    for cid, c in KG["concepts"].items():
        score = sum(1 for kw in c["keywords"] if kw.lower() in t)
        if score > 0:
            matches.append((cid, score))
    matches.sort(key=lambda x: x[1], reverse=True)

    concepts = []
    for cid, score in matches[:3]:
        concepts.append({
            "id": cid,
            "title": KG["concepts"][cid]["title"],
            "confidence": min(0.95, 0.4 + 0.15 * score),
            "prereqs": KG["concepts"][cid].get("prereqs", []),
        })

    needs_clarification = (len(concepts) == 0) or any(p in t for p in ["i'm stuck", "dont understand", "don't understand", "confused"])

    suggested_probes = []
    if needs_clarification:
        suggested_probes = [
            "Which part are you stuck on: (1) rewriting into ax^2+bx+c=0, (2) finding a,b,c, (3) computing Δ, or (4) interpreting Δ?",
            "Share your exact equation and what you tried so far."
        ]

    return {
        "status": "success",
        "concepts": concepts,
        "needs_clarification": needs_clarification,
        "suggested_probes": suggested_probes,
    }

def kg_detect_misconceptions(text: str, concept_id: str) -> dict:
    """Detect common misconceptions for a concept and return diagnostic probes."""
    t = (text or "").lower()
    concept = KG["concepts"].get(concept_id)
    if not concept:
        return {"status": "error", "error_message": f"Unknown concept_id: {concept_id}"}

    for m in concept.get("misconceptions", []):
        if any(tp in t for tp in m["trigger_phrases"]):
            return {
                "status": "success",
                "misconception": {"id": m["id"], "description": m["description"]},
                "probes": m.get("probes", [])[:2],
            }

    return {"status": "success", "misconception": None, "probes": []}

def rag_search(query: str, top_k: int = 5) -> dict:
    """Search the textbook chunks for grounding passages."""
    hits = _rag().search(query=query, top_k=top_k)
    return {
        "status": "success",
        "hits": [
            {"chunk_id": h.chunk_id, "score": h.score, "text": h.text, "meta": h.meta}
            for h in hits
        ],
    }

root_agent = Agent(
    name="math_tutor_quadratics_rag_kg",
    model="gemini-2.0-flash",
    instruction=(
        "You are a Grade 11 math tutor focused on Quadratics (standard form, coefficients, discriminant, nature of roots).\n\n"
        "You have tools:\n"
        "- kg_resolve_concepts: map student text to concept(s) and suggest clarifying probes\n"
        "- kg_detect_misconceptions: detect common misconception patterns and provide 1–2 probes\n"
        "- rag_search: retrieve relevant textbook passages\n\n"
        "Routing policy:\n"
        "1) If the student message is vague/confused, call kg_resolve_concepts and ask at most 2 clarifying probes.\n"
        "2) If the student gives a wrong rule/answer, call kg_resolve_concepts then kg_detect_misconceptions. Ask at most 2 probes.\n"
        "   Then call rag_search to retrieve authoritative textbook content and correct the misconception.\n"
        "3) If the student clearly asks to explain/define something, call rag_search directly and answer using retrieved content.\n"
        "4) Keep explanations short, stepwise, and end with 1 quick check question.\n"
        "5) Never fabricate textbook quotes. If rag_search returns no useful hits, ask for the exact problem statement."
    ),
    tools=[kg_resolve_concepts, kg_detect_misconceptions, rag_search],
)
