from __future__ import annotations

from dataclasses import dataclass

from farm.products import Product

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
        self._active_result_amount = 0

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
        """Количество успешно переданных на склад партий."""
        return self._produced

    def _batch_amounts(self) -> tuple[int, int]:
        """Возвращает количество сырья и продукции с учетом уровня"""
        return self.recipe.amounts(self._level)

    def duration(self) -> int:
        """Время производства на текущем уровне."""
        return self.recipe.duration(self._level)

    def can_start(self) -> bool:
        """Проверяет, можно ли начать производство"""
        if self._busy or self._ready is not None:
            return False

        source_amount, _ = self._batch_amounts()

        return self.warehouse.has({
            self.recipe.source: source_amount
        })


    def start(self) -> bool:
        """Запускает производство, списывая сырьё со склада"""
        if not self.can_start():
            return False
        source_amount, result_amount = self._batch_amounts()

        if not self.warehouse.take({
            self.recipe.source: source_amount
        }):
            return False
        self._busy = True
        self._total = float(self.duration())
        self._remaining = self._total
        self._active_result_amount = result_amount
        return True

    def update(self, dt: float) -> None:
        """Обновляет таймер производства и пытается передать продукцию"""
        if dt < 0:
            raise ValueError("Время dt не может быть отрицательным")
        if self._busy:
            self._remaining -= dt
            if self._remaining <= 0:
                self._busy = False
                self._remaining = 0.0
                self._ready = (
                    self.recipe.result,
                    self._active_result_amount
                )
        if self._ready is not None:
            self._deliver()

    def collect(self) -> bool:
        """Пытается забрать готовую партию и передать её на склад"""
        if self._ready is None:
            return False
        return self._deliver()

    def upgrade(self) -> bool:
        """Улучшает завод, увеличивая количество производимой продукции"""
        if self._level >= MAX_FACTORY_LEVEL:
            return False
        self._level += 1
        return True

    def _deliver(self) -> bool:
        """Передаёт готовую продукцию на склад."""
        if self._ready is None:
            return False
        product, amount = self._ready
        cargo = {
            product: amount
        }
        if not self.warehouse.accept(cargo):
            return False
        self._ready = None
        self._produced += 1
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
    """Сыроварня: производит сыр из молока."""
    kind = "cheese_factory"
    title = "Сыроварня"
    recipe = Recipe(
        source=Product.MILK,
        source_amount=1,
        result=Product.CHEESE,
        result_amount=1,
        seconds=18,
    )
