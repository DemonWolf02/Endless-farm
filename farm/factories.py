from __future__ import annotations

from dataclasses import dataclass

from farm.products import Product

BASE_FACTORY_LEVEL = 1
MAX_FACTORY_LEVEL = 2
LEVEL_SPEED_FACTOR = 0.5


@dataclass(frozen=True)
class Recipe:
    source: Product
    source_amount: int
    result: Product
    result_amount: int
    seconds: int

    def duration(self, level: int) -> int:
        seconds = self.seconds * (LEVEL_SPEED_FACTOR ** (level - BASE_FACTORY_LEVEL))
        return max(1, int(round(seconds)))


class Factory:

    kind = "factory"
    title = "Завод"

    recipe: Recipe

    def __init__(self, warehouse, position: tuple[int, int] = (0, 0)) -> None:
        if getattr(type(self), "recipe", None) is None:
            raise TypeError("У базового класса Factory нет рецепта: нужен наследник")

        self.warehouse = warehouse
        self.position = position
        self._level = BASE_FACTORY_LEVEL
        self._busy = False
        self._remaining = 0.0
        self._total = 0.0
        self._ready: tuple[Product, int] | None = None
        self._produced = 0

    @property
    def level(self) -> int:
        return self._level

    @property
    def is_busy(self) -> bool:
        return self._busy

    @property
    def has_ready_batch(self) -> bool:
        return self._ready is not None

    @property
    def remaining_time(self) -> float:
        return self._remaining

    @property
    def progress(self) -> float:
        if not self._busy or self._total <= 0:
            return 0.0
        return 1.0 - self._remaining / self._total

    @property
    def produced(self) -> int:
        return self._produced

    def duration(self) -> int:
        return self.recipe.duration(self._level)

    def can_start(self) -> bool:
        if self._busy or self._ready is not None:
            return False
        return self.warehouse.has(self.recipe.source, self.recipe.source_amount)

    def start(self) -> bool:
        if not self.can_start():
            return False
        if not self.warehouse.take(self.recipe.source, self.recipe.source_amount):
            return False

        self._busy = True
        self._total = float(self.duration())
        self._remaining = self._total
        return True

    def update(self, dt: float) -> None:
        if self._busy:
            self._remaining -= dt
            if self._remaining <= 0:
                self._busy = False
                self._remaining = 0.0
                self._ready = (self.recipe.result, self.recipe.result_amount)

        if self._ready is not None:
            self._deliver()

    def collect(self) -> bool:
        if self._ready is None:
            return False
        return self._deliver()

    def upgrade(self) -> bool:
        if self._level >= MAX_FACTORY_LEVEL:
            return False
        self._level += 1
        return True

    def _deliver(self) -> bool:
        if self._ready is None:
            return False

        product, amount = self._ready
        if not self.warehouse.deposit(product, amount):
            return False

        self._ready = None
        self._produced += 1
        return True

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(level={self._level}, busy={self._busy}, "
            f"remaining={self._remaining:.1f}, ready={self._ready})"
        )


class Bakery(Factory):
    kind = "bakery"
    title = "Пекарня"
    recipe = Recipe(
        source=Product.EGG,
        source_amount=2,
        result=Product.PASTRY,
        result_amount=1,
        seconds=12,
    )


class CheeseFactory(Factory):
    kind = "cheese_factory"
    title = "Сыроварня"
    recipe = Recipe(
        source=Product.MILK,
        source_amount=3,
        result=Product.CHEESE,
        result_amount=1,
        seconds=18,
    )
