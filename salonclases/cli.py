import argparse
import json
import sys
from pathlib import Path
from typing import List

from salonclases.models import Lesson, Student
from salonclases.simulation import Classroom, SimulationRunner
from salonclases.strategies import StrategyError, build_strategy


def load_lessons(path: Path) -> List[Lesson]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return [
        Lesson(
            title=entry["title"],
            prompt=entry["prompt"],
            difficulty=entry.get("difficulty", 0.5),
        )
        for entry in data
    ]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Simulación de salón de clases.")
    parser.add_argument(
        "--soccer",
        action="store_true",
        help="Inicia el juego de tiros al arco con ecuaciones cuadráticas.",
    )
    parser.add_argument(
        "--rounds",
        type=int,
        default=3,
        help="Número de tiros en el juego de fútbol.",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Semilla para reproducir los tiros del juego de fútbol.",
    )
    parser.add_argument(
        "--students",
        nargs="+",
        default=["Ana", "Luis", "María"],
        help="Lista de nombres de estudiantes.",
    )
    parser.add_argument(
        "--lessons",
        default="data/sample_lessons.json",
        help="Ruta al archivo JSON con lecciones.",
    )
    parser.add_argument(
        "--strategy",
        default="heuristic",
        choices=["heuristic", "openrouter"],
        help="Estrategia para simular respuestas.",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="API key para OpenRouter (si no se define usa OPENROUTER_API_KEY).",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.soccer:
        from salonclases.soccer_game import run_soccer_game

        run_soccer_game(rounds=args.rounds, seed=args.seed)
        return 0
    lessons_path = Path(args.lessons)
    if not lessons_path.exists():
        print(f"No se encontró el archivo de lecciones: {lessons_path}", file=sys.stderr)
        return 1

    try:
        strategy = build_strategy(args.strategy, args.api_key)
    except StrategyError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    students = [Student(name=name, knowledge=0.5) for name in args.students]
    classroom = Classroom(students=students, lessons=load_lessons(lessons_path))
    runner = SimulationRunner(classroom, strategy)
    answers = runner.run()
    print(runner.report(answers))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
