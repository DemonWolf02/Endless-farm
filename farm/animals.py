"""Животные фермы: голод, движение к траве и производство продукции."""

from __future__ import annotations

from typing import TYPE_CHECKING

from farm.pasture import Position, distance
from farm.products import Product

if TYPE_CHECKING:
    from farm.pasture import Pasture

EAT_DISTANCE = 5.0

class Animal:
    """Общий класс животного: управляет голодом и движением.
    
    Новое животное голодное. Голодное идёт по прямой к ближайшей траве и ест её,
    после чего сыто SATIETY_DURATION секунд.
    """

    kind = "animal"
    title = "Животное"
    speed: float = 40.0
    satiety_duration: float = 20.0
    product: Product | None = None
    produce_interval: float = 10.0

    def __init__(self, position: Position) -> None:
        self.position: Position = position
        self._satiety: float = 0.0
        self._production_timer: float = self.produce_interval

    @property
    def is_hungry(self) -> bool:
        """Животное голодно, если сытость закончилась."""
        return self._satiety <= 0

    @property
    def satiety(self) -> float:
        """Сколько секунд животное ещё будет сытым."""
        return self._satiety

    @property
    def production_timer(self) -> float:
        """Сколько секунд сытого времени осталось до следующего продукта."""
        return self._production_timer

    def feed(self) -> None:
        """Накормить животное на полный срок."""
        self._satiety = self.satiety_duration

    def update(self, dt: float, pasture: Pasture) -> None:
        """Продвинуть состояние животного на dt секунд."""
        if self.is_hungry:
            self._seek_and_eat(dt, pasture)
        else:
            fed_time = min(dt, self._satiety)
            self._satiety -= fed_time
            self._produce(fed_time, pasture)

    def _produce(self, dt: float, pasture: Pasture) -> None:
        """Отсчитать таймер и оставить продукт на поле, когда он закончился.

        Таймер идёт только пока животное сытое: голодное производство
        останавливается, а накопленный прогресс сохраняется.
        """
        if self.product is None:
            return
        self._production_timer -= dt
        while self._production_timer <= 0:
            pasture.add_product(self.product, self.position)
            self._production_timer += self.produce_interval

    def _seek_and_eat(self, dt: float, pasture: Pasture) -> None:
        """Идти к ближайшей траве и съесть её, когда дойдёт.

        Ближайшая трава выбирается заново на каждом обновлении, поэтому если пучок
        исчез или его съело другое животное, животное само выберет следующий.
        """

        target = pasture.nearest_grass(self.position)
        if target is None:
            return
        step = self.speed * dt
        remaining = distance(self.position, target.position)
        if remaining > max(step, EAT_DISTANCE):
            self._move_towards(target.position, step, remaining)
            return
        self.position = target.position
        if target.consume():
            self.feed()

    def _move_towards(self, goal: Position, step: float, remaining: float) -> None:
        """Сдвинуться на step по прямой к точке goal."""
        ratio = step / remaining
        x, y = self.position
        self.position = (x + (goal[0] - x) * ratio, y + (goal[1] - y) * ratio)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(position={self.position}, satiety={self._satiety:.1f})"


class Chicken(Animal):
    """Курица: быстро ходит и несёт яйца."""

    kind = "chicken"
    title = "Курица"
    speed = 40.0
    satiety_duration = 20.0
    product = Product.EGG
    produce_interval = 10.0


class Cow(Animal):
    """Корова: медленнее ходит, дольше сыта и даёт молоко."""

    kind = "cow"
    title = "Корова"
    speed = 25.0
    satiety_duration = 30.0
    product = Product.MILK
    produce_interval = 15.0    