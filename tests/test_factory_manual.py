
from farm.factories import Bakery, CheeseFactory
from farm.warehouse import Warehouse
from farm.products import Product


warehouse = Warehouse(capacity=10)

# Добавляем 2 яйца на склад
warehouse.accept({Product.EGG: 2})

bakery = Bakery(warehouse)

# Проверяем запуск
assert bakery.start() is True
assert bakery.is_busy is True

# Проверяем списание яиц
assert warehouse.stock[Product.EGG] == 0

# Проверяем, что нельзя запустить занятый завод
assert bakery.start() is False

# Завершаем производство
bakery.update(12)

# Проверяем результат
assert bakery.is_busy is False
assert warehouse.stock[Product.PASTRY] == 1
assert bakery.produced == 1

# Проверяем улучшение
assert bakery.upgrade() is True
assert bakery.duration() == 6

# Проверяем максимальный уровень
assert bakery.upgrade() is False

print("Все проверки пройдены!")
