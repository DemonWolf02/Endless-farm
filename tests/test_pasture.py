import unittest

from farm.pasture import (
    WELL_CAPACITY,
    WELL_UPGRADED_CAPACITY,
    FieldProduct,
    GrassPatch,
    Well,
)
from farm.products import Product


class WellTestCase(unittest.TestCase):  # Тесты колодца
    def test_starts_full(self):  # На старте колодец полный
        well = Well()
        self.assertEqual(well.water, WELL_CAPACITY)
        self.assertTrue(well.has_water())

    def test_use_spends_one_portion(self):  # Использование тратит одну порцию
        well = Well()
        self.assertTrue(well.use())
        self.assertEqual(well.water, WELL_CAPACITY - 1)

    def test_use_fails_when_empty(self):  # Пустой колодец не даёт воду
        well = Well()
        for _ in range(WELL_CAPACITY):
            well.use()
        self.assertFalse(well.has_water())
        self.assertFalse(well.use())
        self.assertEqual(well.water, 0)

    def test_refill_does_not_exceed_capacity(self):  # Нельзя налить больше вместимости
        well = Well()
        well.use()
        well.use()
        self.assertEqual(well.refill(10), 2)
        self.assertEqual(well.water, WELL_CAPACITY)

    def test_refill_negative_amount_ignored(self):  # Отрицательное пополнение игнорируется
        well = Well()
        well.use()
        self.assertEqual(well.refill(-3), 0)
        self.assertEqual(well.water, WELL_CAPACITY - 1)

    def test_upgrade_increases_capacity(self):  # Улучшение увеличивает вместимость
        well = Well()
        self.assertTrue(well.upgrade())
        self.assertEqual(well.capacity, WELL_UPGRADED_CAPACITY)
        well.refill(100)
        self.assertEqual(well.water, WELL_UPGRADED_CAPACITY)

    def test_upgrade_only_once(self):  # Повторное улучшение невозможно
        well = Well()
        well.upgrade()
        self.assertFalse(well.upgrade())
        self.assertEqual(well.level, 2)


class GrassPatchTestCase(unittest.TestCase):  # Тесты травы
    def test_new_grass_is_alive(self):  # Новая трава живая
        grass = GrassPatch((10, 20), lifetime=5)
        self.assertTrue(grass.is_alive)
        self.assertEqual(grass.position, (10, 20))

    def test_withers_after_lifetime(self):  # Увядание по таймеру
        grass = GrassPatch((0, 0), lifetime=5)
        grass.update(4)
        self.assertTrue(grass.is_alive)
        grass.update(1)
        self.assertFalse(grass.is_alive)

    def test_timer_does_not_go_negative(self):  # Таймер не уходит в минус
        grass = GrassPatch((0, 0), lifetime=2)
        grass.update(10)
        self.assertEqual(grass.remaining, 0)

    def test_consume_removes_grass(self):  # Съеденная трава исчезает
        grass = GrassPatch((0, 0))
        self.assertTrue(grass.consume())
        self.assertFalse(grass.is_alive)

    def test_cannot_consume_twice(self):  # Один пучок нельзя съесть дважды
        grass = GrassPatch((0, 0))
        grass.consume()
        self.assertFalse(grass.consume())

    def test_cannot_consume_withered(self):  # Увядшую траву съесть нельзя
        grass = GrassPatch((0, 0), lifetime=1)
        grass.update(1)
        self.assertFalse(grass.consume())


class FieldProductTestCase(unittest.TestCase):  # Тесты продукции на поле
    def test_new_product_is_alive(self):  # Новый предмет лежит на поле
        item = FieldProduct(Product.EGG, (5, 5), lifetime=10)
        self.assertTrue(item.is_alive)
        self.assertEqual(item.product, Product.EGG)

    def test_disappears_after_lifetime(self):  # Несобранная продукция исчезает
        item = FieldProduct(Product.MILK, (0, 0), lifetime=3)
        item.update(2)
        self.assertTrue(item.is_alive)
        item.update(1)
        self.assertFalse(item.is_alive)

if __name__ == "__main__":
    unittest.main()