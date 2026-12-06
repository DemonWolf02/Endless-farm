import unittest

from farm.pasture import (
    WELL_CAPACITY,
    WELL_UPGRADED_CAPACITY,
    GRASS_LIFETIME,
    GRASS_MIN_DISTANCE,
    PRODUCT_CLICK_RADIUS,
    PRODUCT_LIFETIME,
    FieldProduct,
    GrassPatch,
    Pasture,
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


class PastureWateringTestCase(unittest.TestCase):  # Тесты полива
    def setUp(self):
        self.pasture = Pasture((100, 100, 400, 300))

    def test_contains_inside_and_borders(self):  # Границы поля включены
        self.assertTrue(self.pasture.contains((300, 200)))
        self.assertTrue(self.pasture.contains((100, 100)))
        self.assertTrue(self.pasture.contains((500, 400)))

    def test_contains_outside(self):  # Точка снаружи не попадает
        self.assertFalse(self.pasture.contains((99, 200)))
        self.assertFalse(self.pasture.contains((300, 401)))

    def test_water_creates_grass_and_spends_water(self):  # Успешный полив
        patch = self.pasture.water((200, 200))
        self.assertIsNotNone(patch)
        self.assertEqual(patch.position, (200, 200))
        self.assertEqual(self.pasture.well.water, WELL_CAPACITY - 1)
        self.assertEqual(len(self.pasture.grass), 1)   

    def test_water_outside_field_fails(self):  # Полив вне поля: вода не тратится
        self.assertIsNone(self.pasture.water((10, 10)))
        self.assertEqual(self.pasture.well.water, WELL_CAPACITY)
        self.assertEqual(self.pasture.grass, [])

    def test_water_near_grass_fails(self):  # Рядом уже есть трава
        self.pasture.water((200, 200))
        self.assertIsNone(self.pasture.water((200 + GRASS_MIN_DISTANCE - 1, 200)))
        self.assertEqual(self.pasture.well.water, WELL_CAPACITY - 1)

    def test_water_at_min_distance_allowed(self):  # На границе дистанции полив разрешён
        self.pasture.water((200, 200))
        self.assertIsNotNone(self.pasture.water((200 + GRASS_MIN_DISTANCE, 200)))

    def test_water_without_water_fails(self):  # Нет воды — нет травы
        for i in range(WELL_CAPACITY):
            self.assertIsNotNone(self.pasture.water((110 + i * 60, 150)))
        self.assertEqual(self.pasture.well.water, 0)
        self.assertIsNone(self.pasture.water((300, 350)))
        self.assertEqual(len(self.pasture.grass), WELL_CAPACITY)

    def test_withered_grass_does_not_block_watering(self):  # Увядшая трава не мешает
        patch = self.pasture.water((200, 200))
        patch.update(1000)
        self.assertTrue(self.pasture.can_water((200, 200)))


class PastureNearestGrassTestCase(unittest.TestCase):  # Тесты поиска травы
    def setUp(self):
        self.pasture = Pasture((0, 0, 1000, 1000))

    def test_no_grass_returns_none(self):  # Травы нет
        self.assertIsNone(self.pasture.nearest_grass((0, 0)))

    def test_returns_closest(self):  # Выбирается ближайший пучок
        far = self.pasture.water((500, 500))
        near = self.pasture.water((100, 100))
        self.assertIs(self.pasture.nearest_grass((90, 90)), near)
        self.assertIs(self.pasture.nearest_grass((600, 600)), far)

    def test_skips_dead_grass(self):  # Съеденная трава пропускается
        far = self.pasture.water((500, 500))
        near = self.pasture.water((100, 100))
        near.consume()
        self.assertIs(self.pasture.nearest_grass((90, 90)), far)


class PastureProductsTestCase(unittest.TestCase):  # Тесты продукции на поле
    def setUp(self):
        self.pasture = Pasture((0, 0, 1000, 1000))

    def test_add_product(self):  # Продукция появляется на поле
        item = self.pasture.add_product(Product.EGG, (50, 50))
        self.assertIn(item, self.pasture.products)

    def test_product_at_click(self):  # Находим предмет по клику
        item = self.pasture.add_product(Product.EGG, (50, 50))
        self.assertIs(self.pasture.product_at((50 + PRODUCT_CLICK_RADIUS, 50)), item)

    def test_product_at_miss(self):  # Клик мимо предмета
        self.pasture.add_product(Product.EGG, (50, 50))
        self.assertIsNone(self.pasture.product_at((50 + PRODUCT_CLICK_RADIUS + 1, 50)))

    def test_product_at_picks_nearest(self):  # При наложении берём ближайший
        self.pasture.add_product(Product.EGG, (50, 50))
        milk = self.pasture.add_product(Product.MILK, (60, 50))
        self.assertIs(self.pasture.product_at((58, 50)), milk)

    def test_remove_product(self):  # Склад принял — предмет убран с поля
        item = self.pasture.add_product(Product.MILK, (50, 50))
        self.assertTrue(self.pasture.remove_product(item))
        self.assertIsNone(self.pasture.product_at((50, 50)))

    def test_remove_missing_product(self):  # Повторное удаление не удаётся
        item = self.pasture.add_product(Product.MILK, (50, 50))
        self.pasture.remove_product(item)
        self.assertFalse(self.pasture.remove_product(item))

    def test_uncollected_product_disappears(self):  # Несобранное исчезает по таймеру
        self.pasture.add_product(Product.EGG, (50, 50))
        self.pasture.update(PRODUCT_LIFETIME)
        self.assertEqual(self.pasture.products, [])


class PastureUpdateTestCase(unittest.TestCase):  # Тесты обновления поля
    def test_grass_withers_and_is_removed(self):  # Трава увядает и убирается
        pasture = Pasture((0, 0, 1000, 1000))
        pasture.water((100, 100))
        pasture.update(GRASS_LIFETIME - 1)
        self.assertEqual(len(pasture.grass), 1)
        pasture.update(1)
        self.assertEqual(pasture.grass, [])

    def test_withering_does_not_refund_water(self):  # Вода после увядания не возвращается
        pasture = Pasture((0, 0, 1000, 1000))
        pasture.water((100, 100))
        pasture.update(GRASS_LIFETIME)
        self.assertEqual(pasture.well.water, WELL_CAPACITY - 1)


if __name__ == "__main__":
    unittest.main()