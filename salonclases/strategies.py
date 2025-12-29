import os
from dataclasses import dataclass
from typing import Dict, List, Optional

import requests

from salonclases.models import Lesson, Student


class StrategyError(RuntimeError):
    pass


class BaseStrategy:
    name = "base"

    def respond(self, student: Student, lesson: Lesson) -> Dict[str, float | str]:
        raise NotImplementedError


class HeuristicStrategy(BaseStrategy):
    name = "heuristic"

    def respond(self, student: Student, lesson: Lesson) -> Dict[str, float | str]:
        gap = student.knowledge - lesson.difficulty
        if gap >= 0.2:
            response = f"{student.name} explica el tema con confianza."
            delta = 0.05
        elif gap >= -0.1:
            response = f"{student.name} responde con dudas, pero acierta parte del concepto."
            delta = 0.02
        else:
            response = f"{student.name} se confunde y necesita repasar."
            delta = -0.01
        return {"response": response, "delta": delta}


@dataclass
class OpenRouterConfig:
    api_key: str
    model: str = "openrouter/auto"
    base_url: str = "https://openrouter.ai/api/v1/chat/completions"
    temperature: float = 0.7


class OpenRouterStrategy(BaseStrategy):
    name = "openrouter"

    def __init__(self, config: OpenRouterConfig) -> None:
        self.config = config

    def respond(self, student: Student, lesson: Lesson) -> Dict[str, float | str]:
        system_prompt = (
            "Eres un estudiante en un salón de clases. "
            "Responde como un alumno real, breve y claro."
        )
        user_prompt = (
            f"Alumno: {student.name}\n"
            f"Nivel de conocimiento: {student.knowledge:.2f}\n"
            f"Lección: {lesson.title}\n"
            f"Pregunta: {lesson.prompt}\n"
            "Respuesta del alumno:"
        )
        payload = {
            "model": self.config.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": self.config.temperature,
        }
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        }
        response = requests.post(
            self.config.base_url, json=payload, headers=headers, timeout=30
        )
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"].strip()

        delta = _estimate_delta(student.knowledge, lesson.difficulty, content)
        return {"response": content, "delta": delta}


def _estimate_delta(knowledge: float, difficulty: float, content: str) -> float:
    score = 0.0
    if len(content) > 80:
        score += 0.02
    if "no sé" in content.lower() or "no entiendo" in content.lower():
        score -= 0.03
    gap = knowledge - difficulty
    score += 0.03 if gap >= 0 else -0.01
    return score


def build_strategy(name: str, api_key: Optional[str]) -> BaseStrategy:
    if name == HeuristicStrategy.name:
        return HeuristicStrategy()
    if name == OpenRouterStrategy.name:
        key = api_key or os.environ.get("OPENROUTER_API_KEY")
        if not key:
            raise StrategyError(
                "Se requiere OPENROUTER_API_KEY para usar la estrategia openrouter."
            )
        model = os.environ.get("OPENROUTER_MODEL", "openrouter/auto")
        return OpenRouterStrategy(OpenRouterConfig(api_key=key, model=model))
    raise StrategyError(f"Estrategia desconocida: {name}")
