"""Склад"""
from .products import Product


DEFAULT_CAPACITY = 50
CAPACITY_PER_UPGRADE = 50
MAX_LEVEL = 1


class Warehouse:
    """Склад без срока годности"""

    def __init__(self, capacity: int = DEFAULT_CAPACITY) -> None:
        self._capacity: int = capacity
        self._level: int = 0
        self._stock: dict[Product, int] = {p: 0 for p in Product}

    @property
    def capacity(self) -> int:
        """Максимальная общая вместимость"""
        return self._capacity

    @property
    def level(self) -> int:
        """Текущий уровень улучшения"""
        return self._level

    @property
    def stock(self) -> dict[Product, int]:
        """Копия остатков чтобы внешний код не менял склад напрямую"""
        return dict(self._stock)

    def total(self) -> int:
        """Сколько всего единиц на складе"""
        return sum(self._stock.values())

    def free_space(self) -> int:
        """Сколько ещё влезет"""
        return max(0, self._capacity - self.total())

    def can_accept(self, cargo: dict[Product, int]) -> bool:
        """Влезет ли вся партия целиком"""
        return sum(cargo.values()) <= self.free_space()

    def has(self, cargo: dict[Product, int]) -> bool:
        """Хватает ли на складе всех товаров из партии"""
        return all(self._stock[p] >= q for p, q in cargo.items())

    def accept(self, cargo: dict[Product, int]) -> bool:
        """Принять партию целиком. False - если места не хватает"""
        if not self.can_accept(cargo):
            return False
        for p, q in cargo.items():
            self._stock[p] += q
        return True

    def take(self, cargo: dict[Product, int]) -> bool:
        """Списать партию целиком. False - если товара не хватает"""
        if not self.has(cargo):
            return False
        for p, q in cargo.items():
            self._stock[p] -= q
        return True

    def upgrade(self) -> bool:
        """Увеличить вместимость. False - если уже максимум."""
        if self._level >= MAX_LEVEL:
            return False
        self._level += 1
        self._capacity += CAPACITY_PER_UPGRADE
        return True
