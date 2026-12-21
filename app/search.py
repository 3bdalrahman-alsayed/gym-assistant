"""Search by meaning over the gym's documents."""
import math
from functools import lru_cache
from pathlib import Path
from app.llm import embed

DOCS = Path(__file__).parent.parent / "data" / "docs"


def chunks() -> list[dict]:
    """One chunk per '## ' section."""
    out = []
    for f in sorted(DOCS.glob("*.md")):
        for part in f.read_text(encoding="utf-8").split("\n## ")[1:]:
            out.append({"source": f.name, "text": part.strip()})
    return out


@lru_cache
def index():
    items = chunks()
    return items, embed([c["text"] for c in items])


def cosine(a, b) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.hypot(*a) * math.hypot(*b))


def search(question: str, k: int = 3) -> list[dict]:
    items, vectors = index()
    q = embed([question])[0]
    ranked = sorted(zip(items, vectors), key=lambda p: cosine(q, p[1]), reverse=True)
    return [item for item, _ in ranked[:k]]
