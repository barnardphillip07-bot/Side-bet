"""Pete Repeats: deterministic pre-response repetition screening.

This is an integration component for the existing DingoOS Recovery Engine.
It does not own conversation history, task state, provenance, or incident storage.
Callers supply prior exposures and task-state findings from their authoritative
DingoOS services. Similarity is a screening signal, never proof of semantic
equivalence. Only exact/near-verbatim matches are eligible for automatic
revision; uncertain matches are surfaced for review.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import re
import unicodedata
from typing import Iterable, Mapping, Sequence

PROTOCOL_ID = "PETE-REPEATS"
PROTOCOL_VERSION = "0.1.0"

_WORD = re.compile(r"[^\w]+", re.UNICODE)
_SPACE = re.compile(r"\s+")


@dataclass(frozen=True)
class Exposure:
    """A previously delivered answer or artifact, referenced by its source ID."""

    exposure_id: str
    content: str
    task_id: str | None = None
    status: str = "DELIVERED"
    source_ref: str | None = None


@dataclass(frozen=True)
class Match:
    exposure_id: str
    source_ref: str | None
    similarity: float
    match_kind: str
    prior_status: str
    prior_task_id: str | None


@dataclass(frozen=True)
class RepetitionReport:
    protocol_id: str
    protocol_version: str
    level: str
    decision: str
    reason: str
    matches: tuple[Match, ...]
    explicit_repeat: bool
    task_state_mismatch: bool
    coverage_complete: bool
    coverage_receipt_ref: str | None
    limitations: tuple[str, ...]

    def to_dict(self) -> dict:
        result = asdict(self)
        result["matches"] = [asdict(item) for item in self.matches]
        return result


def normalize_text(value: str) -> str:
    """Normalize for comparison only; never alter or replace the source text."""
    if not isinstance(value, str):
        raise TypeError("content must be a string")
    value = unicodedata.normalize("NFKC", value).casefold()
    value = _WORD.sub(" ", value)
    return _SPACE.sub(" ", value).strip()


def _digest(normalized: str) -> str:
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _shingles(normalized: str, size: int = 3) -> set[tuple[str, ...]]:
    words = normalized.split()
    if not words:
        return set()
    if len(words) < size:
        return {tuple(words)}
    return {tuple(words[i:i + size]) for i in range(len(words) - size + 1)}


def _similarity(left: str, right: str) -> float:
    a, b = _shingles(left), _shingles(right)
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def evaluate_response(
    candidate: str,
    exposures: Iterable[Exposure | Mapping[str, object]],
    *,
    current_task_id: str | None = None,
    task_state_mismatch: bool = False,
    explicit_repeat: bool = False,
    correction_intent: bool = False,
    correction_ref: str | None = None,
    coverage_complete: bool = False,
    coverage_receipt_ref: str | None = None,
    semantic_candidates: Sequence[Mapping[str, object]] = (),
    near_duplicate_threshold: float = 0.90,
    overlap_threshold: float = 0.65,
) -> RepetitionReport:
    """Screen a proposed response against previously delivered material.

    semantic_candidates may contain {exposure_id, score, source_ref}; scores
    must come from an existing, separately governed retrieval/ranking service.
    Semantic candidates are never auto-blocked by this deterministic module.

    IMPORTANT: coverage_complete and coverage_receipt_ref are caller-supplied
    metadata, not authenticated evidence. This component has no receipt
    verifier in v0.1.0 and therefore never grants R0/ALLOW solely because a
    receipt reference is present. Until a trusted verifier is integrated,
    unverified coverage remains R1/REVIEW.
    """
    if not isinstance(candidate, str) or not candidate.strip():
        raise ValueError("candidate response must be a non-empty string")
    for name, threshold in (
        ("near_duplicate_threshold", near_duplicate_threshold),
        ("overlap_threshold", overlap_threshold),
    ):
        if not 0.0 <= threshold <= 1.0:
            raise ValueError(f"{name} must be between 0 and 1")
    if near_duplicate_threshold < overlap_threshold:
        raise ValueError("near_duplicate_threshold must be greater than or equal to overlap_threshold")

    if correction_intent and not (isinstance(correction_ref, str) and correction_ref.strip()):
        raise ValueError("correction_intent requires a non-empty correction_ref")
    if coverage_complete and not (isinstance(coverage_receipt_ref, str) and coverage_receipt_ref.strip()):
        raise ValueError("coverage_complete requires a non-empty coverage_receipt_ref")
    if task_state_mismatch:
        return RepetitionReport(
            PROTOCOL_ID, PROTOCOL_VERSION, "R4", "CONTINUE",
            "The proposed response conflicts with the authoritative current-task/scope state.",
            (), explicit_repeat, True, coverage_complete, coverage_receipt_ref,
            ("Reload authoritative task and scope state before responding.",),
        )
    if explicit_repeat:
        return RepetitionReport(
            PROTOCOL_ID, PROTOCOL_VERSION, "R0", "ALLOW",
            "The user explicitly requested repetition or restatement.",
            (), True, False, coverage_complete, coverage_receipt_ref,
            ("Explicit repeat requests override duplicate suppression when scope is valid.",),
        )

    normalized_candidate = normalize_text(candidate)
    if not normalized_candidate:
        raise ValueError("candidate response must contain comparable text")
    candidate_digest = _digest(normalized_candidate)
    matches: list[Match] = []
    highest = 0.0
    repeated_completed_task = False

    for raw in exposures:
        exposure = raw if isinstance(raw, Exposure) else Exposure(
            exposure_id=str(raw.get("exposure_id", "")),
            content=str(raw.get("content", "")),
            task_id=(str(raw["task_id"]) if raw.get("task_id") is not None else None),
            status=str(raw.get("status", "DELIVERED")),
            source_ref=(str(raw["source_ref"]) if raw.get("source_ref") is not None else None),
        )
        if not exposure.exposure_id or not exposure.content.strip():
            continue
        normalized_prior = normalize_text(exposure.content)
        if not normalized_prior:
            continue
        exact = candidate_digest == _digest(normalized_prior)
        similarity = 1.0 if exact else _similarity(normalized_candidate, normalized_prior)
        if exact or similarity >= overlap_threshold:
            kind = "EXACT" if exact else (
                "NEAR_VERBATIM" if similarity >= near_duplicate_threshold else "SUBSTANTIAL_OVERLAP"
            )
            matches.append(Match(
                exposure.exposure_id, exposure.source_ref, round(similarity, 6),
                kind, exposure.status, exposure.task_id,
            ))
            highest = max(highest, similarity)
            if (
                current_task_id is not None
                and exposure.task_id == current_task_id
                and exposure.status.upper() in {"COMPLETED", "ACCEPTED"}
            ):
                repeated_completed_task = True

    semantic_flags = []
    for item in semantic_candidates:
        try:
            score = float(item.get("score", 0.0))
        except (TypeError, ValueError):
            continue
        if score >= 0.90:
            semantic_flags.append({
                "exposure_id": str(item.get("exposure_id", "")),
                "score": score,
                "source_ref": item.get("source_ref"),
            })

    limitations = [
        "Deterministic lexical screening cannot prove semantic equivalence.",
        "The caller must supply a sufficiently complete, permission-checked exposure set.",
        "Task-state and completion truth must come from authoritative task records.",
        "This component does not authenticate receipt identity, validate receipt schema/signature, or verify inventory scope and inspected surfaces.",
    ]
    if coverage_complete:
        limitations.append(f"Caller-supplied coverage receipt reference (UNVERIFIED): {coverage_receipt_ref}")
    else:
        limitations.append("Exposure coverage is incomplete or unproven; absence of a match is not evidence of no repetition.")

    if correction_intent:
        level, decision = "R0", "ALLOW"
        reason = "The response is an intentional correction; prior material may be repeated where needed to correct it."
        limitations.append(f"Correction intent source reference: {correction_ref}")
    elif repeated_completed_task:
        level, decision = "R3", "CONTINUE"
        reason = "The response repeats a deliverable already completed or accepted for this task."
    elif any(m.match_kind in {"EXACT", "NEAR_VERBATIM"} for m in matches):
        level, decision = "R2", "REVISE"
        reason = "The proposed response substantially repeats previously delivered content."
    elif matches or semantic_flags:
        level, decision = "R1", "REVIEW"
        reason = "Potential repeated material was detected; retain only genuinely new information."
    elif coverage_complete:
        level, decision = "R1", "REVIEW"
        reason = "A receipt reference was supplied, but this component cannot authenticate or independently validate it; absence of a match is not evidence of no repetition."
    else:
        level, decision = "R1", "REVIEW"
        reason = "No match was found, but prior-exposure coverage is incomplete or unproven."

    if semantic_flags:
        limitations.append(
            "Semantic candidates are advisory retrieval signals and were not treated as verified duplicates."
        )
    if highest:
        limitations.append("Lexical similarity is a screening score, not a calibrated probability.")

    return RepetitionReport(
        PROTOCOL_ID, PROTOCOL_VERSION, level, decision, reason,
        tuple(sorted(matches, key=lambda item: (-item.similarity, item.exposure_id))),
        False, task_state_mismatch, coverage_complete, coverage_receipt_ref, tuple(limitations),
    )
