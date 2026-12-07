from __future__ import annotations

from farm.products import Product

Position = tuple[float, float]

WELL_CAPACITY = 5
WELL_UPGRADED_CAPACITY = 10
MAX_WELL_LEVEL = 2


class Well:
    """Колодец: хранит запас воды для полива травы."""
    def __init__(self) -> None:
        self._level: int = 1
        self._water: int = WELL_CAPACITY

    @property
    def water(self) -> int:
        """Сколько воды осталось."""
        return self._water

    @property
    def capacity(self) -> int:
        """Максимальный запас воды при текущем уровне."""
        return WELL_UPGRADED_CAPACITY if self._level >= MAX_WELL_LEVEL else WELL_CAPACITY

    @property
    def level(self) -> int:
        """Уровень колодца."""
        return self._level

    def has_water(self) -> bool:
        """Есть ли хотя бы одна порция воды."""
        return self._water > 0

    def use(self) -> bool:
        """Потратить одну порцию воды. False, если вода закончилась."""
        if self._water <= 0:
            return False
        self._water -= 1
        return True

    def refill(self, amount: int = 1) -> int:
        """Добавить воду, но не больше вместимости. Возвращает, сколько добавлено.
        Монеты за воду списывает FarmGame через Economy, колодец только хранит запас.
        """
        added = max(0, min(amount, self.capacity - self._water))
        self._water += added
        return added

    def upgrade(self) -> bool:
        """Увеличить вместимость колодца. False, если улучшение уже куплено."""
        if self._level >= MAX_WELL_LEVEL:
            return False
        self._level += 1
        return True


GRASS_LIFETIME = 30.0
PRODUCT_LIFETIME = 20.0

class GrassPatch:
    """Пучок травы. Исчезает по таймеру, если его никто не съел."""

    def __init__(self, position: Position, lifetime: float = GRASS_LIFETIME) -> None:
        self.position: Position = position
        self._remaining: float = lifetime
        self._eaten: bool = False

    @property
    def remaining(self) -> float:
        """Сколько секунд осталось до увядания."""
        return self._remaining

    @property
    def is_alive(self) -> bool:
        """Трава ещё на поле: не увяла и не съедена."""
        return not self._eaten and self._remaining > 0

    def update(self, dt: float) -> None:
        """Продвинуть таймер увядания на dt секунд."""
        if self.is_alive:
            self._remaining = max(0.0, self._remaining - dt)

    def consume(self) -> bool:
        """Съесть пучок. False, если его уже нет."""
        if not self.is_alive:
            return False
        self._eaten = True
        return True


class FieldProduct:
    """Предмет на поле (яйцо или молоко), который ждёт сбора."""

    def __init__(self, product: Product, position: Position,
                 lifetime: float = PRODUCT_LIFETIME) -> None:
        self.product: Product = product
        self.position: Position = position
        self._remaining: float = lifetime

    @property
    def remaining(self) -> float:
        """Сколько секунд осталось до исчезновения."""
        return self._remaining

    @property
    def is_alive(self) -> bool:
        """Предмет ещё лежит на поле."""
        return self._remaining > 0

    def update(self, dt: float) -> None:
        """Продвинуть таймер исчезновения на dt секунд."""
        if self.is_alive:
            self._remaining = max(0.0, self._remaining - dt)


GRASS_MIN_DISTANCE = 40.0
PRODUCT_CLICK_RADIUS = 20.0

class Pasture:
    """Поле: граница, колодец и трава. Проверяет клики по своей территории."""

    def __init__(self, bounds: tuple[float, float, float, float]) -> None:
        """bounds — (x, y, ширина, высота) поля в координатах сцены."""
        self.bounds = bounds
        self.well = Well()
        self.grass: list[GrassPatch] = []
        self.products: list[FieldProduct] = []

    def contains(self, position: Position) -> bool:
        """Попадает ли точка внутрь поля (границы включены)."""
        x, y, width, height = self.bounds
        px, py = position
        return x <= px <= x + width and y <= py <= y + height

    def has_grass_near(self, position: Position) -> bool:
        """Есть ли живая трава ближе GRASS_MIN_DISTANCE."""
        return any(
            g.is_alive and distance(g.position, position) < GRASS_MIN_DISTANCE
            for g in self.grass
        )

    def can_plant_grass(self, position: Position) -> bool:
        """Находится ли точка в поле и достаточно ли места для травы."""
        return self.contains(position) and not self.has_grass_near(position)

    def can_water(self, position: Position) -> bool:
        """Можно ли полить: есть место для травы и вода в колодце."""
        return self.can_plant_grass(position) and self.well.has_water()

    def water(self, position: Position) -> GrassPatch | None:
        """Полить землю. При успехе тратит воду и возвращает новый пучок.
        При любой ошибке (вне поля, рядом трава, нет воды) вода не тратится.
        """
        if not self.can_water(position):
            return None
        self.well.use()
        patch = GrassPatch(position)
        self.grass.append(patch)
        return patch

    def nearest_grass(self, position: Position) -> GrassPatch | None:
        """Ближайший живой пучок травы или None, если травы нет."""
        alive = [g for g in self.grass if g.is_alive]
        if not alive:
            return None
        return min(alive, key=lambda g: distance(g.position, position))

    def add_product(self, product: Product, position: Position) -> FieldProduct:
        """Положить на поле яйцо или молоко."""
        item = FieldProduct(product, position)
        self.products.append(item)
        return item

    def product_at(self, position: Position) -> FieldProduct | None:
        """Предмет под кликом. Если их несколько, берётся ближайший."""
        hits = [
            p for p in self.products
            if p.is_alive and distance(p.position, position) <= PRODUCT_CLICK_RADIUS
        ]
        if not hits:
            return None
        return min(hits, key=lambda p: distance(p.position, position))

    def remove_product(self, item: FieldProduct) -> bool:
        """Убрать предмет с поля после того, как склад его принял."""
        if item not in self.products:
            return False
        self.products.remove(item)
        return True

    def update(self, dt: float) -> None:
        """Обновить таймеры и убрать исчезнувшие объекты с поля."""
        for patch in self.grass:
            patch.update(dt)
        self.grass[:] = [patch for patch in self.grass if patch.is_alive]

        for product in self.products:
            product.update(dt)
        self.products[:] = [
            product for product in self.products if product.is_alive
        ]

def distance(a: Position, b: Position) -> float:
    """Расстояние между двумя точками."""
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5