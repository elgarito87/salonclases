from dataclasses import dataclass, field
from typing import Iterable, List

from salonclases.models import Lesson, Student, StudentAnswer
from salonclases.strategies import BaseStrategy


@dataclass
class Classroom:
    students: List[Student] = field(default_factory=list)
    lessons: List[Lesson] = field(default_factory=list)


class SimulationRunner:
    def __init__(self, classroom: Classroom, strategy: BaseStrategy) -> None:
        self.classroom = classroom
        self.strategy = strategy

    def run(self) -> List[StudentAnswer]:
        answers: List[StudentAnswer] = []
        for lesson in self.classroom.lessons:
            for student in self.classroom.students:
                result = self.strategy.respond(student, lesson)
                student.update_knowledge(result["delta"])
                student.history.append(result["response"])
                answers.append(
                    StudentAnswer(
                        student=student.name,
                        lesson=lesson.title,
                        response=result["response"],
                        delta=result["delta"],
                    )
                )
        return answers

    def report(self, answers: Iterable[StudentAnswer]) -> str:
        lines: List[str] = []
        for answer in answers:
            lines.append(f"[{answer.lesson}] {answer.student}: {answer.response}")
            lines.append(f"  Δ conocimiento: {answer.delta:+.2f}")
        lines.append("")
        lines.append("Resumen de conocimiento final:")
        for student in self.classroom.students:
            lines.append(f"- {student.name}: {student.knowledge:.2f}")
        return "\n".join(lines)
