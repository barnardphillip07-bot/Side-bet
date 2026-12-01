"""Small deterministic Study Buddy teaching journey; no LLM or persistent store."""
from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Protocol
from uuid import uuid4

@dataclass(frozen=True)
class Lesson:
    topic: str
    level: str
    objective: str
    explanation: str
    worked_example: str
    question: str

@dataclass(frozen=True)
class Assessment:
    score: int
    passed: bool
    feedback: str
    rubric: tuple[str, ...]

@dataclass(frozen=True)
class SessionResult:
    session_id: str
    topic: str
    level: str
    objective: str
    explanation: str
    worked_example: str
    question: str
    answer: str
    assessment: Assessment
    next_step: str

class ProgressStore(Protocol):
    def save_approved(self, record: dict[str, str]) -> None: ...

class InMemoryProgressStore:
    """Explicit demo adapter; records disappear when the process exits."""
    def __init__(self) -> None:
        self.records: list[dict[str, str]] = []
    def save_approved(self, record: dict[str, str]) -> None:
        self.records.append(dict(record))

class StudyBuddy:
    SUPPORTED_TOPIC = "newton_second_law"
    LEVELS = {"foundation", "intermediate", "advanced"}
    def __init__(self, progress_store: ProgressStore | None = None) -> None:
        self.progress_store = progress_store or InMemoryProgressStore()
        self._lesson: Lesson | None = None
        self._result: SessionResult | None = None
        self._progress_saved = False

    def start(self, topic: str, level: str = "foundation") -> Lesson:
        normalized_topic = topic.strip().lower().replace(" ", "_")
        normalized_level = level.strip().lower()
        if normalized_topic not in {self.SUPPORTED_TOPIC, "newtons_second_law"}:
            raise ValueError("MVP curriculum currently supports only 'newton_second_law'.")
        if normalized_level not in self.LEVELS:
            raise ValueError(f"Level must be one of: {', '.join(sorted(self.LEVELS))}.")
        objective = "Calculate resultant force using F = m × a and state the correct unit."
        explanation = ("Newton's second law says that the resultant force on an object equals "
            "its mass multiplied by its acceleration: F = m × a. Mass is measured in kilograms "
            "(kg), acceleration in metres per second squared (m/s²), and force in newtons (N).")
        if normalized_level == "intermediate":
            explanation += " The law uses the vector resultant: forces in opposite directions must be combined with their signs."
        elif normalized_level == "advanced":
            explanation += " In an inertial frame, this is the constant-mass form of the more general relation F = dp/dt."
        worked_example = "A 2 kg trolley accelerates at 3 m/s². F = 2 × 3 = 6 N."
        question = "A 2 kg object accelerates at 3 m/s². What is the resultant force? Include the unit."
        self._lesson = Lesson(self.SUPPORTED_TOPIC, normalized_level, objective, explanation, worked_example, question)
        self._result = None
        self._progress_saved = False
        return self._lesson

    def assess(self, answer: str) -> Assessment:
        if self._lesson is None:
            raise RuntimeError("Start a lesson before submitting an answer.")
        raw = answer.strip().lower()
        has_value = bool(re.search(r"(?<![\d.])6(?:\.0+)?(?![\d.])", raw)) or bool(re.search(r"\bsix\b", raw))
        has_unit = bool(re.search(r"\b(?:n|newton|newtons)\b", raw))
        score = int(has_value) * 50 + int(has_unit) * 50
        passed = score == 100
        if passed:
            feedback = "Correct: 2 kg × 3 m/s² = 6 N. You identified both magnitude and unit."
            next_step = "Try a problem with forces acting in opposite directions."
        elif has_value:
            feedback = "Your numerical result is right (6), but include the force unit: newtons (N)."
            next_step = "Practise matching each physical quantity with its SI unit."
        elif has_unit:
            feedback = "You included a force unit, but the numerical result should be 6 N."
            next_step = "Repeat the calculation: multiply mass by acceleration."
        else:
            feedback = "Not quite. Use F = m × a: multiply 2 kg by 3 m/s², then state the answer in N."
            next_step = "Review the worked example and try the calculation again."
        assessment = Assessment(score, passed, feedback, ("50%: correct magnitude (6)", "50%: correct force unit (N)"))
        self._result = SessionResult(str(uuid4()), self._lesson.topic, self._lesson.level,
            self._lesson.objective, self._lesson.explanation, self._lesson.worked_example,
            self._lesson.question, answer, assessment, next_step)
        self._progress_saved = False
        return assessment

    def result(self) -> SessionResult:
        if self._result is None:
            raise RuntimeError("Submit an answer before requesting the session result.")
        return self._result

    def approve_progress(self, approved: bool) -> bool:
        if self._result is None:
            raise RuntimeError("Complete an assessment before recording progress.")
        if not approved:
            return False
        if self._progress_saved:
            return True
        r = self._result
        self.progress_store.save_approved({"session_id": r.session_id, "topic": r.topic,
            "level": r.level, "score": str(r.assessment.score), "passed": str(r.assessment.passed).lower()})
        self._progress_saved = True
        return True
