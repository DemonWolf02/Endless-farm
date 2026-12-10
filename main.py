"""Точка входа игры «Бесконечная ферма»."""

import argparse
import sys
from collections import Counter
from contextlib import contextmanager
from time import monotonic
from typing import Iterator

from farm.economy import DEFAULT_DIFFICULTY, START_BUDGET
from farm.results import save_result
from farm.save import load_game, save_game, save_path
from farm.ui import run


INSTANCE_MUTEX = r"Local\EndlessFarm-49c55c22-54a9-4afa-a20c-eb97085113a8"
ERROR_ALREADY_EXISTS = 183


@contextmanager
def single_instance() -> Iterator[bool]:
    """Проверить, что игра ещё не запущена в текущем сеансе Windows."""
    if sys.platform != "win32":
        yield True
        return

    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    create_mutex = kernel32.CreateMutexW
    create_mutex.argtypes = (wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR)
    create_mutex.restype = wintypes.HANDLE
    close_handle = kernel32.CloseHandle
    close_handle.argtypes = (wintypes.HANDLE,)
    close_handle.restype = wintypes.BOOL

    ctypes.set_last_error(0)
    handle = create_mutex(None, False, INSTANCE_MUTEX)
    error = ctypes.get_last_error()
    if not handle:
        raise ctypes.WinError(error)

    try:
        yield error != ERROR_ALREADY_EXISTS
    finally:
        close_handle(handle)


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
    with single_instance() as can_start:
        if not can_start:
            print("Игра уже запущена.", file=sys.stderr)
            return
        run_session(args.player, args.difficulty)


def run_session(player: str, difficulty: str) -> None:
    """Запустить игру и сохранить итоги после выхода."""
    path = save_path(player, difficulty)
    game = load_game(player, difficulty, path)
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


if __name__ == "__main__":
    main()
