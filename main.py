"""Точка входа игры «Бесконечная ферма»."""

import argparse

from farm.economy import DEFAULT_DIFFICULTY, START_BUDGET
from farm.game import FarmGame
from farm.ui import run


def main() -> None:
    """Прочитать параметры запуска и открыть игру."""
    parser = argparse.ArgumentParser(description="Бесконечная ферма")
    parser.add_argument("--player", default="Игрок", help="Имя игрока")
    parser.add_argument(
        "--difficulty",
        choices=tuple(START_BUDGET),
        default=DEFAULT_DIFFICULTY,
        help="Уровень сложности",
    )
    args = parser.parse_args()
    run(FarmGame(args.player, args.difficulty))


if __name__ == "__main__":
    main()