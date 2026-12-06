from .products import Product


START_BUDGET = {"easy": 300, "normal": 200, "hard": 100}
DEFAULT_DIFFICULTY = "normal"

# Прайсы на всё
SELL_PRICES = {
    Product.EGG: 5,
    Product.MILK: 8,
    Product.PASTRY: 15,
    Product.CHEESE: 20,
}

# Стоимость животных и остального для покупки
ANIMAL_PRICES = {"chicken": 50, "cow": 120}
FACTORY_PRICES = {"bakery": 150, "cheese_factory": 200}

# Стоимость воды и баффов
WATER_PRICE = 10
UPGRADE_PRICES = {
    "warehouse": 100,
    "truck": 80,
    "well": 50,
    "bakery": 120,
    "cheese_factory": 150,
}


def start_budget(difficulty: str) -> int:
    """Смотрим какая сложность. Если неизвестно, то normal"""
    return START_BUDGET.get(difficulty, START_BUDGET[DEFAULT_DIFFICULTY])


class Economy:
    """В принципе вся экономика. Баланс + деньги в сессии"""

    def __init__(self, difficulty: str) -> None:
        self._balance: int = start_budget(difficulty)
        self._revenue: int = 0

    @property
    def balance(self) -> int:
        """Текущий баланс"""
        return self._balance

    @property
    def revenue(self) -> int:
        """Выручка от продаж"""
        return self._revenue

    def spend(self, amount: int) -> bool:
        """Списывание монет с условием, если их не хватает"""
        if amount > self._balance:
            return False
        self._balance -= amount
        return True

    def earn(self, amount: int) -> None:
        """Начислить монеты и в баланс, и в выручку"""
        self._balance += amount
        self._revenue += amount