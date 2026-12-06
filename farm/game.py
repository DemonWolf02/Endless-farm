"""Состояние игры «Бесконечная ферма»."""

from random import uniform

from farm.economy import ANIMAL_PRICES, WATER_PRICE, Economy
from farm.pasture import Pasture
from farm.animals import Animal, Chicken, Cow
from farm.warehouse import Warehouse

PASTURE_BOUNDS = (220, 160, 520, 310)
ANIMAL_TYPES = {Chicken.kind: Chicken, Cow.kind: Cow}


class FarmGame:
    """Хранит состояние одной игровой сессии."""

    def __init__(self, player: str, difficulty: str) -> None:
        self.player = player
        self.economy = Economy(difficulty)
        self.pasture = Pasture(PASTURE_BOUNDS)
        self.animals: list[Animal] = []
        self.warehouse = Warehouse()

    def buy_animal(self, kind: str) -> bool:
        """Купить животное и разместить его в центральной части пастбища."""
        animal_type = ANIMAL_TYPES.get(kind)
        if animal_type is None or not self.economy.spend(ANIMAL_PRICES[kind]):
            return False

        x, y, width, height = self.pasture.bounds
        position = (
            x + uniform(0.25, 0.75) * width,
            y + uniform(0.35, 0.65) * height,
        )
        self.animals.append(animal_type(position))
        return True

    def water_at(self, position: tuple[int, int]) -> None:
        """Передать координаты клика механике полива."""
        self.pasture.water(position)

    def interact_at(self, position: tuple[int, int]) -> None:
        """Собрать продукт под курсором или полить землю."""
        item = self.pasture.product_at(position)
        if item is None:
            self.water_at(position)
        elif self.warehouse.accept({item.product: 1}):
            self.pasture.remove_product(item)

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
        for animal in self.animals:
            animal.update(dt, self.pasture)