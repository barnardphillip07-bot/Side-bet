"""Interactive demo: PYTHONPATH=src python -m study_buddy."""
from .service import StudyBuddy

def main() -> None:
    print("DingoOS Study Buddy — MVP demonstration")
    print("Curriculum: Newton's second law (newton_second_law)")
    level = input("Level [foundation/intermediate/advanced] (foundation): ").strip() or "foundation"
    buddy = StudyBuddy()
    try:
        lesson = buddy.start("newton_second_law", level)
    except ValueError as exc:
        print(f"Input error: {exc}")
        return
    print(f"\nObjective: {lesson.objective}\n")
    print(lesson.explanation)
    print(f"\nWorked example: {lesson.worked_example}\n")
    answer = input(f"{lesson.question}\nYour answer: ")
    assessment = buddy.assess(answer)
    print(f"\nScore: {assessment.score}/100 — {'PASS' if assessment.passed else 'RETRY'}")
    print(assessment.feedback)
    print(f"Next step: {buddy.result().next_step}")
    consent = input("\nSave this progress in temporary demo memory? [y/N]: ").strip().lower() == "y"
    buddy.approve_progress(consent)
    print("Progress saved for this process only." if consent else "No progress saved.")
    print("Demo memory is in-memory only and is erased when the process exits.")

if __name__ == "__main__":
    main()
