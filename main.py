"""Точка входа игры «Бесконечная ферма»."""

import argparse

from farm.economy import DEFAULT_DIFFICULTY, START_BUDGET
from farm.results import save_result
from farm.save import load_game, save_game, save_path
from farm.ui import run
from collections import Counter
from time import monotonic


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
    path = save_path(args.player, args.difficulty)
    game = load_game(args.player, args.difficulty, path)
    starting_revenue = game.economy.revenue
    started_at = monotonic()
    run(game)
    duration_seconds = round(monotonic() - started_at, 2)

    save_game(game, path)
    save_result(
        player=game.player,
        difficulty=game.difficulty,
        duration_seconds=duration_seconds,
        revenue=game.economy.revenue - starting_revenue,
        balance=game.economy.balance,
        sold_products=game.truck.sold_products,
        farm_state={
            "animals": dict(Counter(animal.kind for animal in game.animals)),
            "factories": {kind: factory.level for kind, factory in game.factories.items()},
            "warehouse": {
                product.value: amount for product, amount in game.warehouse.stock.items()
            },
            "warehouse_capacity": game.warehouse.capacity,
            "well_water": game.pasture.well.water,
            "truck_level": game.truck.level,
            "truck_in_transit": game.truck.is_traveling,
        },
    )
    run(FarmGame(args.player, args.difficulty))


if __name__ == "__main__":
    main()