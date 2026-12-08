"""Машина перевозит товары со склада на рынок."""

from farm.economy import ANIMAL_SELL_PRICES, SELL_PRICES
from farm.products import Product
from farm.warehouse import Warehouse


TRUCK_CAPACITY = 10
UPGRADED_TRUCK_CAPACITY = 20
MAX_TRUCK_LEVEL = 2
TRIP_SECONDS = 10.0


class Truck:
    """Хранит груз и отсчитывает время поездки туда и обратно."""

    def __init__(self) -> None:
        self._level = 1
        self._cargo: dict[Product, int] = {}
        self._animals: dict[str, int] = {}
        self._remaining = 0.0
        self._legacy_bonus = 0
        self._sold_products: dict[Product, int] = {}

    @property
    def sold_products(self) -> dict[Product, int]:
        """Вернуть количество товаров, проданных за текущий запуск."""
        return self._sold_products.copy()

    @property
    def is_traveling(self) -> bool:
        return bool(self._cargo or self._animals)

    @property
    def level(self) -> int:
        """Текущий уровень машины."""
        return self._level

    @property
    def capacity(self) -> int:
        """Сколько единиц товара вмещает машина."""
        return UPGRADED_TRUCK_CAPACITY if self.level == MAX_TRUCK_LEVEL else TRUCK_CAPACITY

    @property
    def can_upgrade(self) -> bool:
        """Машину можно улучшить, пока она стоит на ферме."""
        return not self.is_traveling and self.level < MAX_TRUCK_LEVEL

    def upgrade(self) -> bool:
        """Увеличить вместимость машины."""
        if not self.can_upgrade:
            return False
        self._level += 1
        return True

    @property
    def progress(self) -> float:
        """Показать, какая доля всей поездки пройдена."""
        if not self.is_traveling:
            return 0.0
        return 1.0 - self._remaining / TRIP_SECONDS

    def send(
        self, warehouse: Warehouse, *, cargo: dict[Product, int] | None = None,
        animals: dict[str, int] | None = None,
    ) -> bool:
        """Забрать со склада партию и начать поездку."""
        if self.is_traveling:
            return False

        animals = animals or {}
        if cargo is None:
            cargo = {} if animals else self.market_cargo(warehouse)
        if (
            not (cargo or animals)
            or any(amount <= 0 for amount in cargo.values())
            or any(kind not in ANIMAL_SELL_PRICES or amount <= 0 for kind, amount in animals.items())
            or sum(cargo.values()) + sum(animals.values()) > self.capacity
            or not warehouse.take(cargo)
        ):
            return False

        self._cargo = dict(cargo)
        self._animals = dict(animals)
        self._remaining = TRIP_SECONDS
        return True

    def market_cargo(self, warehouse: Warehouse) -> dict[Product, int]:
        """Рассчитать груз обычной продажи в пределах вместимости машины."""
        cargo: dict[Product, int] = {}
        remaining_space = self.capacity
        for product, in_stock in warehouse.stock.items():
            amount = min(in_stock, remaining_space)
            if amount:
                cargo[product] = amount
                remaining_space -= amount
            if not remaining_space:
                break
        return cargo

    def update(self, dt: float) -> int:
        """Вернуть выручку один раз, при возвращении машины."""
        if not self.is_traveling:
            return 0

        self._remaining = max(0.0, self._remaining - dt)
        if self._remaining > 0:
            return 0

        revenue = sum(
            SELL_PRICES[product] * amount
            for product, amount in self._cargo.items()
        ) + sum(
            ANIMAL_SELL_PRICES[kind] * amount for kind, amount in self._animals.items()
        ) + self._legacy_bonus
        for product, amount in self._cargo.items():
            self._sold_products[product] = self._sold_products.get(product, 0) + amount
        self._cargo.clear()
        self._animals.clear()
        self._legacy_bonus = 0
        return revenue
