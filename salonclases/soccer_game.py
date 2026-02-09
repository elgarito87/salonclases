from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Iterable, Tuple


@dataclass(frozen=True)
class ShotScenario:
    a: float
    b: float
    c: float
    goal_distance: float
    goal_width: float

    @property
    def equation(self) -> str:
        return f"y = {self.a:.2f}x² + {self.b:.2f}x + {self.c:.2f}"

    def landing_points(self) -> Tuple[float, float]:
        discriminant = self.b**2 - 4 * self.a * self.c
        root_term = math.sqrt(discriminant)
        x1 = (-self.b + root_term) / (2 * self.a)
        x2 = (-self.b - root_term) / (2 * self.a)
        return x1, x2

    def landing_distance(self) -> float:
        x1, x2 = self.landing_points()
        return max(x1, x2)

    def is_goal(self, landing_distance: float) -> bool:
        half_width = self.goal_width / 2
        return self.goal_distance - half_width <= landing_distance <= self.goal_distance + half_width


def _generate_valid_shot(rng: random.Random, goal_distance: float, goal_width: float) -> ShotScenario:
    while True:
        a = rng.uniform(-1.5, -0.3)
        b = rng.uniform(4.0, 9.0)
        c = rng.uniform(0.2, 1.5)
        discriminant = b**2 - 4 * a * c
        if discriminant <= 0:
            continue
        scenario = ShotScenario(a=a, b=b, c=c, goal_distance=goal_distance, goal_width=goal_width)
        landing = scenario.landing_distance()
        if landing > 0:
            return scenario


def generate_shots(
    rounds: int,
    *,
    goal_distance: float = 20.0,
    goal_width: float = 3.0,
    seed: int | None = None,
) -> Iterable[ShotScenario]:
    rng = random.Random(seed)
    for _ in range(rounds):
        yield _generate_valid_shot(rng, goal_distance, goal_width)


def run_soccer_game(rounds: int = 3, *, seed: int | None = None) -> None:
    print("\n⚽ Juego de tiros al arco: resuelve ecuaciones cuadráticas")
    print("Objetivo: calcular dónde cae la pelota usando la fórmula general.\n")

    goals = 0
    for index, shot in enumerate(generate_shots(rounds, seed=seed), start=1):
        print(f"Tiro {index}/{rounds}")
        print(f"Trayectoria: {shot.equation}")
        print(
            "Encuentra las raíces de la ecuación (y=0) y escribe la distancia positiva donde cae la pelota."
        )
        print(
            f"El arco está a {shot.goal_distance:.1f} m y mide {shot.goal_width:.1f} m de ancho."
        )
        try:
            user_input = input("Distancia donde cae la pelota (m): ").strip().replace(",", ".")
            landing = float(user_input)
        except ValueError:
            print("Entrada inválida. Se pierde el intento.\n")
            continue

        if shot.is_goal(landing):
            goals += 1
            print("¡Gol! Tu cálculo dejó la pelota dentro del arco.\n")
        else:
            real_landing = shot.landing_distance()
            print(
                "No fue gol. La pelota cayó en "
                f"{real_landing:.2f} m. Ajusta tu fórmula.\n"
            )

    print(f"Marcador final: {goals} goles de {rounds} intentos.")
