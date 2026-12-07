from __future__ import annotations

from dataclasses import dataclass

from farm.products import Product
from farm.warehouse import Warehouse

BASE_FACTORY_LEVEL = 1
MAX_FACTORY_LEVEL = 2


@dataclass(frozen=True)
class Recipe:
    """Рецепт производства на заводе"""
    source: Product
    source_amount: int
    result: Product
    result_amount: int
    seconds: int

    def duration(self, level: int) -> int:
        """Возвращает время производства, которое не зависит от уровня"""
        return self.seconds

    def amounts(self, level: int) -> tuple[int, int]:
        """Возвращает количество сырья и продукции с учетом уровня"""
        multiplier = max(BASE_FACTORY_LEVEL, level)

        return (
            self.source_amount * multiplier,
            self.result_amount * multiplier
        )


class Factory:
    """Базовый класс завода"""
    kind = "factory"
    title = "Завод"

    recipe: Recipe

    def __init__(self, warehouse: Warehouse, position: tuple[int, int] = (0, 0)) -> None:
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
        self._batch_size = 0

    @property
    def level(self) -> int:
        """Текущий уровень завода"""
        return self._level

    @property
    def is_busy(self) -> bool:
        """Занят ли завод производством"""
        return self._busy

    @property
    def has_ready_batch(self) -> bool:
        """Есть ли готовая партия продукции"""
        return self._ready is not None

    @property
    def remaining_time(self) -> float:
        """Сколько секунд осталось до окончания производства"""
        return self._remaining

    @property
    def progress(self) -> float:
        """Прогресс производства от 0.0 до 1.0"""
        if not self._busy or self._total <= 0:
            return 0.0
        return 1.0 - self._remaining / self._total

    @property
    def produced(self) -> int:
        """Количество выпущенных партий"""
        return self._produced

    def _batch_amounts(self) -> tuple[int, int]:
        """Возвращает количество сырья и продукции с учетом уровня"""
        return self.recipe.amounts(self._level)

    def duration(self) -> int:
        """Время производства на текущем уровне"""
        return self.recipe.duration(self._level)

    @property
    def batch_size(self) -> int:
        """Количество изделий в текущей партии"""
        return self._batch_size

    @property
    def available_batch_size(self) -> int:
        """Сколько изделий можно запустить одновременно с имеющимся сырьём"""
        if self.is_busy or self.has_ready_batch:
            return 0
        stock = self.warehouse.stock[self.recipe.source]
        max_source, _ = self._batch_amounts()
        return min(max_source, stock) // self.recipe.source_amount

    def can_start(self) -> bool:
        """Проверить, хватает ли сырья хотя бы на одно изделие"""
        return self.available_batch_size > 0

    def start(self, batch_size: int | None = None) -> bool:
        """Запустить партию, списав нужное сырьё со склада"""
        available = self.available_batch_size
        amount = available if batch_size is None else batch_size
        if not 1 <= amount <= available:
            return False
        source_amount, _ = self.recipe.amounts(amount)
        if not self.warehouse.take({self.recipe.source: source_amount}):
            return False
        self._batch_size = amount
        self._busy = True
        self._total = float(self.duration())
        self._remaining = self._total
        return True

    def update(self, dt: float) -> None:
        """Обновляет таймер производства. Готовая партия ждёт сбора"""
        if dt < 0:
            raise ValueError("Время dt не может быть отрицательным")
        if self._busy:
            self._remaining -= dt
            if self._remaining <= 0:
                self._busy = False
                self._remaining = 0.0
                self._ready = (
                    self.recipe.result,
                    self.recipe.result_amount * self.batch_size,
                )

    def collect(self) -> bool:
        """Пытается забрать готовую партию и передать её на склад"""
        if self._ready is None:
            return False
        return self._deliver()

    def release_batch(self) -> tuple[Product, int] | None:
        """Передать готовую партию для размещения на поле"""
        batch = self._ready
        if batch is not None:
            self._ready = None
            self._batch_size = 0
            self._produced += 1
        return batch

    def upgrade(self) -> bool:
        """Улучшает завод, увеличивая количество производимой продукции"""
        if self._level >= MAX_FACTORY_LEVEL:
            return False
        self._level += 1
        return True

    def _deliver(self) -> bool:
        """Передаёт готовую продукцию на склад"""
        if self._ready is None:
            return False
        product, amount = self._ready
        cargo = {
            product: amount
        }
        if not self.warehouse.accept(cargo):
            return False
        self.release_batch()
        return True

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}("
            f"level={self._level}, "
            f"busy={self._busy}, "
            f"remaining={self._remaining:.1f}, "
            f"ready={self._ready})"
        )


class Bakery(Factory):
    """Пекарня: производит выпечку из яиц"""
    kind = "bakery"
    title = "Пекарня"
    recipe = Recipe(
        source=Product.EGG,
        source_amount=1,
        result=Product.PASTRY,
        result_amount=1,
        seconds=12,
    )


class CheeseFactory(Factory):
    """Сыроварня: производит сыр из молока"""
    kind = "cheese_factory"
    title = "Сыроварня"
    recipe = Recipe(
        source=Product.MILK,
        source_amount=1,
        result=Product.CHEESE,
        result_amount=1,
        seconds=18,
    )
