"""NL hints → doql:// URI (for nlp2uri resolve layer)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from uri2doql.uri import uri_for_block, uri_for_file, uri_for_generate


@dataclass(frozen=True)
class ResolvedDoqlUri:
    uri: str
    confidence: float
    match_reason: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "uri": self.uri,
            "confidence": self.confidence,
            "match_reason": self.match_reason,
        }


_GENERATE_HINTS = ("generate", "wygeneruj", "stwórz", "create", "build app")
_APP_HINTS = ("app", "manifest", "projekt", "project")
_FILE_HINTS = (".doql", "doql file", "plik doql", "app.doql")
_WORKFLOW_HINTS = frozenset({"workflow", "install", "test"})
_ENTITY_HINTS: dict[str, str] = {
    "contact": "Contact",
    "kontakt": "Contact",
    "workflow": "install",
    "install": "install",
    "test": "test",
    "cli": "cli",
}


def _block_uri(file: str | None, *parts: str) -> str:
    if file:
        return uri_for_block(*parts, file=file)
    return "doql://block/" + "/".join(parts)


def _resolve_entity_hits(normalized: str, *, file: str | None) -> list[ResolvedDoqlUri]:
    hits: list[ResolvedDoqlUri] = []
    for hint, name in _ENTITY_HINTS.items():
        if hint not in normalized:
            continue
        if hint in _WORKFLOW_HINTS:
            uri = _block_uri(file, "workflow", name)
        elif hint == "cli":
            uri = _block_uri(file, "interface", "cli", "page", "doql")
        else:
            uri = _block_uri(file, "entity", name)
        hits.append(
            ResolvedDoqlUri(
                uri=uri,
                confidence=0.72,
                match_reason=f"block:{name.lower()}",
            ),
        )
    return hits


def _dedupe_by_confidence(hits: list[ResolvedDoqlUri]) -> list[ResolvedDoqlUri]:
    seen: set[str] = set()
    unique: list[ResolvedDoqlUri] = []
    for hit in sorted(hits, key=lambda h: h.confidence, reverse=True):
        if hit.uri in seen:
            continue
        seen.add(hit.uri)
        unique.append(hit)
    return unique


def resolve_prompt_to_doql_uri(
    prompt: str,
    *,
    file: str | None = None,
    dest: str | None = None,
) -> list[ResolvedDoqlUri]:
    """Resolve a natural-language prompt into ranked ``doql://`` URI candidates."""
    normalized = re.sub(r"\s+", " ", prompt.lower().strip())
    if not normalized:
        return []

    hits: list[ResolvedDoqlUri] = []

    if any(h in normalized for h in _GENERATE_HINTS):
        hits.append(
            ResolvedDoqlUri(
                uri=uri_for_generate(prompt, dest=dest),
                confidence=0.85,
                match_reason="nlp2doql:generate",
            ),
        )

    if any(h in normalized for h in _APP_HINTS):
        hits.append(
            ResolvedDoqlUri(
                uri=_block_uri(file, "app"),
                confidence=0.78,
                match_reason="block:app",
            ),
        )

    hits.extend(_resolve_entity_hits(normalized, file=file))

    if any(h in normalized for h in _FILE_HINTS):
        path = file or "app.doql.less"
        hits.append(
            ResolvedDoqlUri(
                uri=uri_for_file(path, dest=dest),
                confidence=0.8,
                match_reason="file:doql_manifest",
            ),
        )

    return _dedupe_by_confidence(hits)
