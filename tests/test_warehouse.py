import unittest

from farm.products import Product
from farm.warehouse import Warehouse


class WarehouseTestCase(unittest.TestCase):
    def test_accept_and_total(self): # Успешный приём партии
        w = Warehouse()
        self.assertTrue(w.accept({Product.EGG: 10, Product.MILK: 5}))
        self.assertEqual(w.total(), 15)
        self.assertEqual(w.stock[Product.EGG], 10)
        self.assertEqual(w.stock[Product.MILK], 5)

    def test_accept_fails_when_not_enough_space(self): # Отказ, если партия больше свободного места
        w = Warehouse(capacity=10)
        # Пытаемся положить 12 яиц в склад на 10
        self.assertFalse(w.accept({Product.EGG: 12}))
        self.assertEqual(w.total(), 0) # Склад не изменился

    def test_accept_fails_atomically(self): # Если один товар не влезает, не влезает вся партия
        w = Warehouse(capacity=10)
        w.accept({Product.MILK: 8})
        # Пытаемся положить 5 яиц (всего будет 13 > 10)
        self.assertFalse(w.accept({Product.EGG: 5}))
        self.assertEqual(w.total(), 8) # Молоко осталось, яйца не добавились

    def test_take(self): # Успешное списание
        w = Warehouse()
        w.accept({Product.PASTRY: 10})
        self.assertTrue(w.take({Product.PASTRY: 4}))
        self.assertEqual(w.stock[Product.PASTRY], 6)

    def test_take_fails_when_not_enough_goods(self): # Отказ, если товара не хватает
        w = Warehouse()
        w.accept({Product.CHEESE: 2})
        self.assertFalse(w.take({Product.CHEESE: 5}))
        self.assertEqual(w.stock[Product.CHEESE], 2) # Остаток не изменился

    def test_upgrade_increases_capacity(self): # Улучшение увеличивает вместимость
        w = Warehouse(capacity=100)
        self.assertEqual(w.level, 0)
        self.assertTrue(w.upgrade())
        self.assertEqual(w.level, 1)
        self.assertEqual(w.capacity, 150) # 100 + 50

    def test_upgrade_max_level(self): # Нельзя улучшить выше максимума
        w = Warehouse()
        for _ in range(5): # MAX_LEVEL = 5
            w.upgrade()
        self.assertEqual(w.level, 5)
        self.assertFalse(w.upgrade()) # Шестой раз вернет False
        self.assertEqual(w.capacity, 350) # 100 + 5*50


if __name__ == "__main__":
    unittest.main()