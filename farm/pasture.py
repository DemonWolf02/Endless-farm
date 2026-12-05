from __future__ import annotations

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