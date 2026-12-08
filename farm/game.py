"""Состояние игры «Бесконечная ферма»."""

from random import uniform

from farm.economy import ANIMAL_PRICES, FACTORY_PRICES, UPGRADE_PRICES, WATER_PRICE, Economy
from farm.pasture import MAX_WELL_LEVEL, Pasture
from farm.animals import Animal, Chicken, Cow
from farm.warehouse import MAX_LEVEL as MAX_WAREHOUSE_LEVEL, Warehouse
from farm.truck import Truck
from farm.products import Product
from farm.factories import MAX_FACTORY_LEVEL, Bakery, CheeseFactory, Factory

TEST_PLAYER = "HESOYAM"
TEST_START_BALANCE = 100000
PASTURE_BOUNDS = (220, 160, 520, 310)
ANIMAL_TYPES = {Chicken.kind: Chicken, Cow.kind: Cow}
FACTORY_TYPES = {Bakery.kind: Bakery, CheeseFactory.kind: CheeseFactory}
FACTORY_OUTPUT_POSITIONS = {
    Bakery.kind: ((94, 388), (139, 388), (94, 429), (139, 429)),
    CheeseFactory.kind: ((866, 388), (821, 388), (866, 429), (821, 429)),
}


class FarmGame:
    """Хранит состояние одной игровой сессии."""

    def __init__(self, player: str, difficulty: str) -> None:
        self.player = player
        self.difficulty = difficulty
        initial_balance = TEST_START_BALANCE if player == TEST_PLAYER else None
        self.economy = Economy(difficulty, initial_balance=initial_balance)
        self.economy = Economy(difficulty)
        self.pasture = Pasture(PASTURE_BOUNDS)
        self.animals: list[Animal] = []
        self.truck = Truck()
        self.warehouse = Warehouse()
        self.factories: dict[str, Factory] = {}


    def buy_factory(self, kind: str) -> bool:
        """Купить завод по цене из экономики игры."""
        factory_type = FACTORY_TYPES.get(kind)
        if factory_type is None or kind in self.factories:
            return False
        if not self.economy.spend(FACTORY_PRICES[kind]):
            return False

        self.factories[kind] = factory_type(self.warehouse)
        return True

    def upgrade_factory(self, kind: str) -> bool:
        """Оплатить увеличение вместимости партии."""
        factory = self.factories.get(kind)
        if factory is None or factory.level >= MAX_FACTORY_LEVEL:
            return False
        if not self.economy.spend(UPGRADE_PRICES[kind]):
            return False

        return factory.upgrade()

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

    def interact_at(self, position: tuple[int, int]) -> bool | None:
        """Вернуть результат сбора или None при клике по земле."""
        item = self.pasture.product_at(position)
        if item is None:
            self.pasture.water(position)
            return None
        if not self.warehouse.accept({item.product: 1}):
            return False
        self.pasture.remove_product(item)
        return True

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

    def send_truck(
        self, *, cargo: dict[Product, int] | None = None,
        animals: dict[str, int] | None = None,
    ) -> bool:
        """Отправить груз и убрать с фермы погруженных животных."""
        loaded_animals = []
        for kind, amount in (animals or {}).items():
            available = [animal for animal in self.animals if animal.kind == kind]
            if not 0 < amount <= len(available):
                return False
            loaded_animals.extend(available[:amount])

        if not self.truck.send(self.warehouse, cargo=cargo, animals=animals):
            return False

        for animal in loaded_animals:
            self.animals.remove(animal)
        return True

    def upgrade_warehouse(self) -> bool:
        """Оплатить расширение склада."""
        if self.warehouse.level >= MAX_WAREHOUSE_LEVEL:
            return False
        if not self.economy.spend(UPGRADE_PRICES["warehouse"]):
            return False
        return self.warehouse.upgrade()

    def upgrade_well(self) -> bool:
        """Оплатить увеличение запаса воды."""
        well = self.pasture.well
        if well.level >= MAX_WELL_LEVEL:
            return False
        if not self.economy.spend(UPGRADE_PRICES["well"]):
            return False
        return well.upgrade()

    def upgrade_truck(self) -> bool:
        """Купить улучшение машины, если она на ферме и хватает денег."""
        if not self.truck.can_upgrade:
            return False
        if not self.economy.spend(UPGRADE_PRICES["truck"]):
            return False
        return self.truck.upgrade()

    def update(self, dt: float) -> None:
        """Обновить состояние фермы за dt секунд."""
        self.pasture.update(dt)
        revenue = self.truck.update(dt)
        if revenue > 0:
            self.economy.earn(revenue)
        for animal in self.animals:
            animal.update(dt, self.pasture)

        self.animals = [
            animal for animal in self.animals
            if animal.time_before_starvation > 0
        ]

        for kind, factory in self.factories.items():
            factory.update(dt)
            batch = factory.release_batch()
            if batch is None:
                continue

            product, amount = batch
            positions = FACTORY_OUTPUT_POSITIONS[kind]
            for _ in range(amount):
                position = next(
                    (spot for spot in positions if self.pasture.product_at(spot) is None),
                    positions[0],
                )
                self.pasture.add_product(product, position)