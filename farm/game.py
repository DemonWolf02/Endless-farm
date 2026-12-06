"""Состояние игры «Бесконечная ферма»."""

from farm.economy import WATER_PRICE, Economy
from farm.pasture import Pasture

PASTURE_BOUNDS = (220, 160, 520, 310)


class FarmGame:
    """Хранит состояние одной игровой сессии."""

    def __init__(self, player: str, difficulty: str) -> None:
        self.player = player
        self.economy = Economy(difficulty)
        self.pasture = Pasture(PASTURE_BOUNDS)

    def water_at(self, position: tuple[int, int]) -> None:
        """Передать координаты клика механике полива."""
        self.pasture.water(position)

    def refill_well(self) -> bool:
        """Пополнить колодец до максимума за установленную цену."""
        well = self.pasture.well
        missing_water = well.capacity - well.water

        if missing_water == 0:
            return False
        if not self.economy.spend(WATER_PRICE):
            return False

        well.refill(missing_water)
        return True

    def update(self, dt: float) -> None:
        """Обновить состояние фермы за dt секунд."""
        self.pasture.update(dt)