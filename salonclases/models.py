from dataclasses import dataclass, field
from typing import List


@dataclass
class Student:
    name: str
    knowledge: float = 0.5
    history: List[str] = field(default_factory=list)

    def update_knowledge(self, delta: float) -> None:
        self.knowledge = max(0.0, min(1.0, self.knowledge + delta))


@dataclass
class Lesson:
    title: str
    prompt: str
    difficulty: float = 0.5


@dataclass
class StudentAnswer:
    student: str
    lesson: str
    response: str
    delta: float
