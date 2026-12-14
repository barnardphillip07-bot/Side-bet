"""EIS-002 deterministic pilot primitives; not a scientific certification service."""
from __future__ import annotations
from datetime import datetime, timezone
import hashlib
import json
import math
from typing import Iterable, Mapping, Any

WEIGHTS = {"D": 0.20, "M": 0.20, "E": 0.20, "R": 0.15, "U": 0.15, "C": 0.10}


def leverage_multiplier(unique_verified_reuses: int, *, k: float = 0.10, cap: float = 2.0) -> float:
    if isinstance(unique_verified_reuses, bool) or not isinstance(unique_verified_reuses, int) or unique_verified_reuses < 0:
        raise ValueError("reuse count must be a non-negative integer")
    if k < 0 or cap < 1:
        raise ValueError("k must be >= 0 and cap must be >= 1")
    return min(cap, 1.0 + k * math.log1p(unique_verified_reuses))


def contribution_score(components: Mapping[str, float], unique_verified_reuses: int = 0,
                       *, k: float = 0.10, cap: float = 2.0) -> dict[str, float]:
    if set(components) != set(WEIGHTS):
        raise ValueError("provide exactly D, M, E, R, U, C; missing values are not imputed")
    for key, value in components.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= 100:
            raise ValueError(f"{key} must be finite and in [0, 100]")
    base = sum(WEIGHTS[key] * float(components[key]) for key in WEIGHTS)
    lam = leverage_multiplier(unique_verified_reuses, k=k, cap=cap)
    return {"base_score": base, "unique_verified_reuses": unique_verified_reuses,
            "lambda": lam, "total_score": min(100.0, base * lam)}


def bkt_update(p_mastery: float, correct: bool, *, p_learn: float,
               p_guess: float, p_slip: float) -> float:
    vals = (p_mastery, p_learn, p_guess, p_slip)
    if any(not math.isfinite(x) or not 0 <= x <= 1 for x in vals):
        raise ValueError("BKT probabilities must be finite and in [0, 1]")
    if p_guess >= 1 or p_slip >= 1:
        raise ValueError("guess and slip probabilities must be < 1")
    if correct:
        numerator = p_mastery * (1 - p_slip)
        denominator = numerator + (1 - p_mastery) * p_guess
    else:
        numerator = p_mastery * p_slip
        denominator = numerator + (1 - p_mastery) * (1 - p_guess)
    posterior = p_mastery if denominator == 0 else numerator / denominator
    return posterior + (1 - posterior) * p_learn


def retention_schedule_score(p_mastery: float, elapsed_days: float, half_life_days: float) -> float:
    """Optional review-priority approximation; not canonical BKT."""
    if not 0 <= p_mastery <= 1 or elapsed_days < 0 or half_life_days <= 0:
        raise ValueError("invalid retention parameters")
    return p_mastery * 2.0 ** (-elapsed_days / half_life_days)


def topological_order(prerequisites: Mapping[str, Iterable[str]]) -> list[str]:
    graph = {key: list(value) for key, value in prerequisites.items()}
    for node, parents in graph.items():
        missing = set(parents) - set(graph)
        if missing:
            raise ValueError(f"{node} has missing prerequisites: {sorted(missing)}")
    temporary, permanent, order = set(), set(), []
    def visit(node: str) -> None:
        if node in permanent:
            return
        if node in temporary:
            raise ValueError("prerequisite cycle detected")
        temporary.add(node)
        for parent in graph[node]:
            visit(parent)
        temporary.remove(node)
        permanent.add(node)
        order.append(node)
    for node in graph:
        visit(node)
    return order


class HashChainLedger:
    """In-memory demonstration ledger; durable persistence and signing are not implemented."""
    def __init__(self) -> None:
        self.events: list[dict[str, Any]] = []

    def append(self, *, event_type: str, contribution_id: str, recipient_id: str,
               amount: float, adjudication_ref: str, timestamp: str | None = None) -> dict[str, Any]:
        allowed = {"CREDIT_PENDING", "CREDIT_RELEASED", "CREDIT_ESCROWED",
                   "CREDIT_TRANSFERRED", "CREDIT_REVERSED", "CREDIT_EXPIRED",
                   "ADJUSTMENT_REVIEWED"}
        if event_type not in allowed or not math.isfinite(amount) or amount < 0:
            raise ValueError("invalid event type or amount")
        previous = self.events[-1]["event_hash"] if self.events else "0" * 64
        payload = {"event_id": f"ledger-{len(self.events)+1:06d}", "event_type": event_type,
                   "contribution_id": contribution_id, "recipient_id": recipient_id,
                   "amount": float(amount), "currency": "DINGOOS_INTERNAL_CREDIT",
                   "timestamp": timestamp or datetime.now(timezone.utc).isoformat(),
                   "previous_hash": previous, "adjudication_ref": adjudication_ref}
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        payload["event_hash"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        self.events.append(payload)
        return dict(payload)

    def verify(self) -> bool:
        previous = "0" * 64
        for event in self.events:
            payload = {key: value for key, value in event.items() if key != "event_hash"}
            if payload.get("previous_hash") != previous:
                return False
            canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            if digest != event.get("event_hash"):
                return False
            previous = digest
        return True
