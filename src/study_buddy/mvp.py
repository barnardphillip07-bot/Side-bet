"""Small deterministic Study Buddy teaching loop.

This is an isolated demonstration, not the authenticated DingoOS/C4PO runtime.
Answer assessment is lexical evidence matching, not semantic understanding.
Progress persistence is deliberately not implemented; callers must supply an
explicitly approved persistence adapter in a later, separately gated phase.
"""
from __future__ import annotations

from dataclasses import dataclass
import argparse
import json
import re
from typing import Iterable


@dataclass(frozen=True)
class RubricCriterion:
    criterion_id: str
    description: str
    evidence_terms: tuple[str, ...]

    def __post_init__(self) -> None:
        if not self.criterion_id.strip() or not self.description.strip():
            raise ValueError("criterion_id and description are required")
        if not self.evidence_terms or any(not term.strip() for term in self.evidence_terms):
            raise ValueError("each criterion needs at least one non-empty evidence term")


@dataclass(frozen=True)
class Lesson:
    topic: str
    level: str
    objective: str
    explanation: str
    worked_example: str
    diagnostic_question: str
    rubric: tuple[RubricCriterion, ...]

    def __post_init__(self) -> None:
        required = (self.topic, self.level, self.objective, self.explanation,
                    self.worked_example, self.diagnostic_question)
        if any(not value.strip() for value in required):
            raise ValueError("all lesson fields are required")
        if not self.rubric:
            raise ValueError("at least one rubric criterion is required")


@dataclass(frozen=True)
class CriterionResult:
    criterion_id: str
    description: str
    met: bool
    matched_terms: tuple[str, ...]


@dataclass(frozen=True)
class SessionResult:
    topic: str
    objective: str
    score: int
    total: int
    criterion_results: tuple[CriterionResult, ...]
    feedback: str
    next_step: str
    assessment_method: str = "transparent lexical evidence matching; not semantic grading"


def _normalise(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.casefold()))


def evaluate_answer(lesson: Lesson, answer: str) -> SessionResult:
    """Match explicitly declared rubric evidence terms; never infer mastery."""
    if not answer.strip():
        raise ValueError("learner answer must not be empty")
    tokens = _normalise(answer)
    results = []
    for criterion in lesson.rubric:
        matched = tuple(term for term in criterion.evidence_terms
                        if _normalise(term).issubset(tokens))
        results.append(CriterionResult(criterion.criterion_id, criterion.description,
                                       bool(matched), matched))
    score = sum(result.met for result in results)
    missing = [result.description for result in results if not result.met]
    if not missing:
        feedback = ("Your answer contains evidence for every listed rubric criterion. "
                    "This is a checklist result, not proof of understanding.")
        next_step = "Try a new problem and explain why the method applies."
    else:
        feedback = ("Your answer contains evidence for some criteria. Revisit: "
                    + "; ".join(missing) + ".")
        next_step = "Revise your answer to address the missing criteria, then try again."
    return SessionResult(lesson.topic, lesson.objective, score, len(results),
                         tuple(results), feedback, next_step)


def run_session(lesson: Lesson, answer: str, *, approve_progress: bool = False,
                progress_sink=None) -> SessionResult:
    """Run one lesson/diagnostic. Persist only with explicit consent and adapter.

    The adapter is intentionally absent from this MVP. Passing approval without
    a sink raises rather than silently creating a second memory store.
    """
    result = evaluate_answer(lesson, answer)
    if approve_progress:
        if progress_sink is None:
            raise RuntimeError("progress persistence is unavailable: authenticated Knowledge Snowflake adapter required")
        progress_sink.save_approved_progress({
            "topic": result.topic, "objective": result.objective,
            "score": result.score, "total": result.total,
            "assessment_method": result.assessment_method,
        })
    return result


def demo_lesson() -> Lesson:
    return Lesson(
        topic="Newton's second law", level="introductory",
        objective="Explain how net force, mass and acceleration are related.",
        explanation=("Newton's second law states that an object's acceleration is determined "
                     "by the net force acting on it and its mass. In the simple constant-mass "
                     "case, F_net = m a."),
        worked_example=("A 2 kg trolley experiences a net force of 6 N. Its acceleration is "
                        "a = F_net / m = 6 / 2 = 3 m/s^2."),
        diagnostic_question=("In your own words, explain why a 2 kg trolley under a 6 N net "
                             "force accelerates at 3 m/s^2. State the relationship and units."),
        rubric=(
            RubricCriterion("R1", "Identifies net force as the cause of acceleration",
                            ("net force", "force")),
            RubricCriterion("R2", "Relates acceleration to force divided by mass",
                            ("acceleration", "mass")),
            RubricCriterion("R3", "Includes the correct acceleration units",
                            ("m/s^2", "m/s2")),
        ),
    )


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the isolated Study Buddy teaching-loop demo")
    parser.add_argument("--answer", help="learner answer; omit for interactive prompt")
    args = parser.parse_args(argv)
    lesson = demo_lesson()
    print(f"Topic: {lesson.topic} ({lesson.level})")
    print(f"Objective: {lesson.objective}\n")
    print("Lesson:", lesson.explanation)
    print("Worked example:", lesson.worked_example)
    print("\nDiagnostic:", lesson.diagnostic_question)
    answer = args.answer if args.answer is not None else input("\nYour answer: ")
    result = run_session(lesson, answer)
    print(json.dumps({
        "score": f"{result.score}/{result.total}",
        "assessment_method": result.assessment_method,
        "criteria": [r.__dict__ for r in result.criterion_results],
        "feedback": result.feedback, "next_step": result.next_step,
        "progress_saved": False,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
