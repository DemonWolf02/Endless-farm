from .products import Product


START_BUDGET = {"easy": 500, "normal": 300, "hard": 150}
DEFAULT_DIFFICULTY = "normal"

# Цены на всё
SELL_PRICES = {
    Product.EGG: 10,
    Product.MILK: 40,
    Product.PASTRY: 40,
    Product.CHEESE: 160,
}

# Стоимость животных и остального для покупки
ANIMAL_PRICES = {"chicken": 100, "cow": 500}
ANIMAL_SELL_PRICES = {kind: price // 2 for kind, price in ANIMAL_PRICES.items()}
FACTORY_PRICES = {"bakery": 200, "cheese_factory": 800}

# Стоимость воды и улучшений
WATER_PRICE = 20
UPGRADE_PRICES = {
    "warehouse": 150,
    "truck": 300,
    "well": 300,
    "bakery": 300,
    "cheese_factory": 1000,
}


def start_budget(difficulty: str) -> int:
    """Смотрим какая сложность. Если неизвестно, то normal"""
    return START_BUDGET.get(difficulty, START_BUDGET[DEFAULT_DIFFICULTY])


class Economy:
    """В принципе вся экономика. Баланс + деньги в сессии"""

    def __init__(self, difficulty: str, *, initial_balance: int | None = None) -> None:
        self._balance = start_budget(difficulty) if initial_balance is None else initial_balance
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
