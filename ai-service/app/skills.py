"""Skill name cleanup.

The LLM (and job APIs) write the same skill many ways: "ReactJS", "react.js",
"React". If we compared raw strings, "ReactJS" and "React" would count as a
missing skill. So before scoring, every skill goes through `normalize()`.

`ALIASES` maps a cleaned-up spelling to one canonical key. Add to it whenever
you see a pair that should match but doesn't (your evals will show these).
"""

import re

ALIASES = {
    "js": "javascript",
    "ecmascript": "javascript",
    "ts": "typescript",
    "reactjs": "react",
    "react.js": "react",
    "nodejs": "node.js",
    "node": "node.js",
    "expressjs": "express",
    "express.js": "express",
    "nextjs": "next.js",
    "py": "python",
    "python3": "python",
    "postgres": "postgresql",
    "mssql": "sql server",
    "microsoft sql server": "sql server",
    "k8s": "kubernetes",
    "amazon web services": "aws",
    "gcp": "google cloud",
    "llm": "llms",
    "large language models": "llms",
    "retrieval augmented generation": "rag",
    "retrieval-augmented generation": "rag",
    "ci/cd": "ci/cd",
    "machine learning": "machine learning",
    "ml": "machine learning",
}


def normalize(skill: str) -> str:
    """Lowercase, trim, collapse spaces, then apply aliases."""
    key = re.sub(r"\s+", " ", skill.strip().lower())
    return ALIASES.get(key, key)


def dedupe(skills: list[str]) -> list[str]:
    """Remove duplicates by normalized name, keeping the first spelling seen."""
    seen: set[str] = set()
    out: list[str] = []
    for s in skills:
        key = normalize(s)
        if key and key not in seen:
            seen.add(key)
            out.append(s.strip())
    return out
