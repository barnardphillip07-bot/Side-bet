"""Deterministic, rebuildable Encyclopaedia and Dictionary discovery projection.

The projection is ephemeral: it is rebuilt from exact Knowledge Snowflake
object/version records. It is never a second canonical store.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from typing import Any, Iterable, Mapping, Sequence


@dataclass(frozen=True)
class SourcePointer:
    object_id: str
    version: int
    sha256: str


@dataclass(frozen=True)
class SearchHit:
    pointer: SourcePointer
    title: str
    kind: str
    classification: str
    score: int
    reasons: tuple[str, ...]
    snippet: str
    provenance: Any
    dependencies: tuple[Any, ...]


@dataclass(frozen=True)
class DictionaryResolution:
    term: str
    canonical_term: str
    definition: str
    pointer: SourcePointer
    match_type: str


@dataclass(frozen=True)
class _ProjectionRow:
    pointer: SourcePointer
    title: str
    kind: str
    classification: str
    text: str
    provenance: Any
    dependencies: tuple[Any, ...]


def _payload(entry: Any) -> Mapping[str, Any]:
    """Return a searchable mapping for JSON objects and ordinary text payloads.

    CommonGround contributions are stored as UTF-8 text, while many recovered
    Snowflake records are JSON objects. Discovery must support both without
    changing or reserializing the canonical payload bytes.
    """
    raw = getattr(entry, "payload", b"{}")
    try:
        if hasattr(entry, "json_payload"):
            value = entry.json_payload()
        elif isinstance(raw, bytes):
            value = json.loads(raw.decode("utf-8"))
        elif isinstance(raw, str):
            value = json.loads(raw)
        else:
            value = raw
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
        value = raw.decode("utf-8", errors="replace") if isinstance(raw, bytes) else str(raw)

    if isinstance(value, Mapping):
        return value
    return {"body": value}


def _field(value: Any, name: str, default: Any = None) -> Any:
    if isinstance(value, Mapping):
        return value.get(name, default)
    return getattr(value, name, default)


def _flatten(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, Mapping):
        return " ".join(_flatten(v) for _, v in sorted(value.items(), key=lambda x: str(x[0])))
    if isinstance(value, (list, tuple)):
        return " ".join(_flatten(v) for v in value)
    if isinstance(value, (str, int, float, bool)):
        return str(value)
    return ""


def _tokens(value: str) -> tuple[str, ...]:
    return tuple(re.findall(r"[\w'-]+", value.casefold(), flags=re.UNICODE))


def _make_row(entry: Any) -> _ProjectionRow:
    payload = _payload(entry)
    if not isinstance(payload, Mapping):
        raise ValueError("Snowflake entry payload must be a JSON object")
    object_id = str(_field(entry, "object_id", "") or "")
    version = int(_field(entry, "version", 0) or 0)
    digest = str(_field(entry, "plaintext_sha256", "") or "")
    raw_payload = _field(entry, "payload", None)
    if isinstance(raw_payload, str):
        raw_bytes = raw_payload.encode("utf-8")
    elif isinstance(raw_payload, bytes):
        raw_bytes = raw_payload
    else:
        raise ValueError("exact raw payload bytes are required for digest verification")
    if not object_id or version < 1 or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("exact object ID, positive version and SHA-256 are required")
    actual_digest = hashlib.sha256(raw_bytes).hexdigest()
    if actual_digest != digest:
        raise ValueError("Snowflake payload SHA-256 does not match exact raw payload bytes")
    provenance = _field(entry, "provenance", None)
    title = str(
        payload.get("title") or payload.get("name")
        or _field(provenance, "title") or object_id
    )
    kind = str(_field(entry, "kind", "") or payload.get("kind") or "")
    classification = str(_field(entry, "classification", "") or payload.get("classification") or "")
    body = _flatten({k: v for k, v in payload.items() if k not in {"binary", "attachments"}})
    return _ProjectionRow(
        pointer=SourcePointer(object_id, version, digest),
        title=title,
        kind=kind,
        classification=classification,
        text=body,
        provenance=provenance,
        dependencies=tuple(_field(entry, "dependencies", ()) or ()),
    )


def search_entries(
    entries: Sequence[Any],
    query: str,
    *,
    kind: str | None = None,
    classification: str | None = None,
    object_ids: Iterable[str] | None = None,
    limit: int = 20,
) -> list[SearchHit]:
    """Rebuild a deterministic projection and return exact-version source hits.

    Ranking is deliberately transparent: exact title phrase (100), title token
    (20 each), exact body phrase (10), body token (2 each). No semantic score,
    hidden trust score, or mutable popularity signal is used.
    """
    phrase = " ".join(str(query or "").casefold().split())
    query_tokens = _tokens(phrase)
    if not phrase or not query_tokens:
        return []
    if limit < 1:
        raise ValueError("limit must be positive")
    allowed_ids = set(object_ids) if object_ids is not None else None
    rows = [_make_row(entry) for entry in entries]
    hits: list[SearchHit] = []
    for row in rows:
        if kind and row.kind != kind:
            continue
        if classification and row.classification != classification:
            continue
        if allowed_ids is not None and row.pointer.object_id not in allowed_ids:
            continue
        title_fold = row.title.casefold()
        body_fold = row.text.casefold()
        title_tokens = set(_tokens(title_fold))
        body_tokens = set(_tokens(body_fold))
        score = 0
        reasons: list[str] = []
        if phrase in title_fold:
            score += 100
            reasons.append("exact-title-phrase:+100")
        title_matches = sum(token in title_tokens for token in query_tokens)
        if title_matches:
            score += 20 * title_matches
            reasons.append(f"title-token-matches:{title_matches}:+{20 * title_matches}")
        if phrase in body_fold:
            score += 10
            reasons.append("exact-content-phrase:+10")
        body_matches = sum(token in body_tokens for token in query_tokens)
        if body_matches:
            score += 2 * body_matches
            reasons.append(f"content-token-matches:{body_matches}:+{2 * body_matches}")
        if not score:
            continue
        snippet_source = row.text
        index = snippet_source.casefold().find(phrase)
        if index < 0:
            index = min((snippet_source.casefold().find(t) for t in query_tokens
                         if snippet_source.casefold().find(t) >= 0), default=0)
        start = max(0, index - 90)
        snippet = snippet_source[start:start + 240].strip()
        hits.append(SearchHit(
            pointer=row.pointer, title=row.title, kind=row.kind,
            classification=row.classification, score=score,
            reasons=tuple(reasons), snippet=snippet,
            provenance=row.provenance, dependencies=row.dependencies,
        ))
    hits.sort(key=lambda h: (-h.score, h.title.casefold(),
                             h.pointer.object_id, h.pointer.version))
    return hits[:limit]


def resolve_dictionary_term(entries: Sequence[Any], term: str) -> DictionaryResolution | None:
    """Resolve exact canonical terms or aliases from versioned dictionary entries."""
    needle = " ".join(str(term or "").casefold().split())
    if not needle:
        return None
    matches: list[DictionaryResolution] = []
    for entry in entries:
        row = _make_row(entry)
        if row.kind not in {"DICTIONARY_TERM", "DICTIONARY_ENTRY"}:
            continue
        payload = _payload(entry)
        canonical = str(payload.get("term") or payload.get("title") or "").strip()
        definition = str(payload.get("definition") or "").strip()
        aliases = payload.get("aliases") or []
        if not canonical or not definition:
            continue
        if canonical.casefold() == needle:
            match_type = "canonical"
        elif any(str(alias).casefold().strip() == needle for alias in aliases):
            match_type = "alias"
        else:
            continue
        matches.append(DictionaryResolution(
            term=str(term), canonical_term=canonical, definition=definition,
            pointer=row.pointer, match_type=match_type,
        ))
    if not matches:
        return None
    matches.sort(key=lambda x: (0 if x.match_type == "canonical" else 1,
                               x.canonical_term.casefold(),
                               x.pointer.object_id, x.pointer.version))
    return matches[0]


def dependency_lineage(entries: Sequence[Any], object_id: str, version: int) -> list[SourcePointer]:
    """Return deterministic transitive source pointers without inventing missing nodes.

    Dependencies may be mappings with object_id/version or two-item tuples.
    Missing targets are ignored in the display result but remain visible on the
    referring hit as unresolved dependency metadata.
    """
    rows = [_make_row(entry) for entry in entries]
    by_key = {(r.pointer.object_id, r.pointer.version): r for r in rows}
    root = (object_id, version)
    if root not in by_key:
        raise KeyError(f"object version not found: {object_id}@{version}")
    seen: set[tuple[str, int]] = set()
    ordered: list[SourcePointer] = []
    stack = [root]
    while stack:
        current = stack.pop()
        row = by_key.get(current)
        if row is None:
            continue
        deps: list[tuple[str, int]] = []
        for dep in row.dependencies:
            if isinstance(dep, Mapping):
                dep_id, dep_version = dep.get("object_id"), dep.get("version")
            elif isinstance(dep, (list, tuple)) and len(dep) == 2:
                dep_id, dep_version = dep
            else:
                continue
            if dep_id is not None and dep_version is not None:
                deps.append((str(dep_id), int(dep_version)))
        for key in sorted(deps, reverse=True):
            if key not in seen:
                seen.add(key)
                if key in by_key:
                    ordered.append(by_key[key].pointer)
                    stack.append(key)
    return ordered
