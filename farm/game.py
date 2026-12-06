"""Состояние игры «Бесконечная ферма»."""

from farm.economy import Economy
from farm.pasture import Pasture

PASTURE_BOUNDS = (100, 100, 760, 420)


class FarmGame:
    """Хранит состояние одной игровой сессии."""

    def __init__(self, player: str, difficulty: str) -> None:
        self.player = player
        self.economy = Economy(difficulty)
        self.pasture = Pasture(PASTURE_BOUNDS)