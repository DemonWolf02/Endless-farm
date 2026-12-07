import unittest
from farm.factories import Bakery, CheeseFactory
from farm.warehouse import Warehouse
from farm.products import Product

class TestFactory(unittest.TestCase):
    def setUp(self):
        """Создаёт склад перед каждым тестом"""
        self.warehouse = Warehouse(capacity=10)

    def test_bakery_start_with_resources(self):
        """Пекарня запускается, если на складе есть яйца"""
        self.warehouse.accept({Product.EGG: 1})
        bakery= Bakery(self.warehouse)
        self.assertTrue(bakery.can_start())
        self.assertTrue(bakery.start())
        self.assertTrue(bakery.is_busy)

    def test_bakery_cannot_start_without_resources(self):
        """Пекарня не запускается без яиц"""
        bakery = Bakery(self.warehouse)
        self.assertFalse(bakery.can_start())
        self.assertFalse(bakery.start())
        self.assertFalse(bakery.is_busy)

    def test_resources_are_taken_on_start(self):
        """При запуске производства яйца списываются со склада"""
        self.warehouse.accept({Product.EGG: 1})
        bakery = Bakery(self.warehouse)
        bakery.start()
        self.assertEqual(self.warehouse.stock[Product.EGG], 0)

    def test_production_finishes(self):
        """После завершения таймера выпечку забирают вручную"""
        self.warehouse.accept({Product.EGG: 1})
        bakery = Bakery(self.warehouse)
        bakery.start()
        bakery.update(12)
        self.assertFalse(bakery.is_busy)
        self.assertTrue(bakery.has_ready_batch)
        self.assertEqual(self.warehouse.stock[Product.PASTRY], 0)
        self.assertTrue(bakery.collect())
        self.assertEqual(self.warehouse.stock[Product.PASTRY], 1)
        self.assertEqual(bakery.produced, 1)

    def test_upgrade_increases_production_amount(self):
        """Улучшение увеличивает количество продукции, но не ускоряет время"""
        bakery = Bakery(self.warehouse)
        self.assertEqual(bakery.duration(), 12)
        self.assertTrue(bakery.upgrade())
        self.assertEqual(bakery.duration(), 12)
        source_amount, result_amount = bakery._batch_amounts()
        self.assertEqual(source_amount, 2)
        self.assertEqual(result_amount, 2)

    def test_cannot_start_while_busy(self):
        """Нельзя запустить уже работающую пекарню повторно"""
        self.warehouse.accept({Product.EGG: 4})
        bakery = Bakery(self.warehouse)

        self.assertTrue(bakery.start())
        self.assertFalse(bakery.start())

    def test_negative_dt_raises_error(self):
        """Отрицательное время вызывает ошибку"""
        bakery = Bakery(self.warehouse)
        with self.assertRaises(ValueError):
            bakery.update(-1)

    def test_production_timer_decreases(self):
        """Таймер производства уменьшается после обновления"""
        self.warehouse.accept({Product.EGG: 1})
        bakery = Bakery(self.warehouse)
        bakery.start()
        bakery.update(3)
        self.assertEqual(bakery.remaining_time, 9)

    def test_production_progress(self):
        """Прогресс производства рассчитывается правильно"""
        self.warehouse.accept({Product.EGG: 1})
        bakery = Bakery(self.warehouse)
        bakery.start()
        bakery.update(3)
        self.assertEqual(bakery.progress, 0.25)

    def test_collect_delivers_waiting_batch(self):
        """Отложенная продукция поступает на склад после освобождения места"""
        warehouse = Warehouse(capacity=3)
        warehouse.accept({Product.EGG: 1})
        bakery = Bakery(warehouse)
        bakery.start()
        warehouse.accept({Product.MILK: 3})
        bakery.update(12)
        warehouse.take({Product.MILK: 1})
        self.assertTrue(bakery.collect())
        self.assertFalse(bakery.has_ready_batch)
        self.assertEqual(warehouse.stock[Product.PASTRY], 1)
        self.assertEqual(bakery.produced, 1)

    def test_upgrade_max_level(self):
        """Нельзя улучшить завод выше максимального уровня"""
        bakery = Bakery(self.warehouse)
        self.assertTrue(bakery.upgrade())
        self.assertFalse(bakery.upgrade())
        self.assertEqual(bakery.level,2)

    def test_bakery_level_two_produces_two_products(self):
        """Пекарня второго уровня производит два продукта из двух яиц за 12 секунд"""
        self.warehouse.accept({Product.EGG: 2})
        bakery = Bakery(self.warehouse)
        bakery.upgrade()
        self.assertEqual(bakery.duration(),12)
        self.assertTrue(bakery.start())
        self.assertEqual(self.warehouse.stock[Product.EGG], 0)
        bakery.update(12)
        self.assertTrue(bakery.collect())
        self.assertEqual(self.warehouse.stock[Product.PASTRY], 2)
        self.assertEqual(bakery.produced, 1)

    def test_cheese_factory_level_two_produces_two_products(self):
        """Сыроварня второго уровня производит два сыра из двух единиц молока"""
        self.warehouse.accept({Product.MILK: 2})
        factory = CheeseFactory(self.warehouse)
        factory.upgrade()
        self.assertEqual(factory.duration(), 18)
        self.assertTrue(factory.start())
        self.assertEqual(self.warehouse.stock[Product.MILK], 0)
        factory.update(18)
        self.assertTrue(factory.collect())
        self.assertEqual(self.warehouse.stock[Product.CHEESE], 2)
        self.assertEqual(factory.produced, 1)

    def test_cheese_factory_production(self):
        """Сыроварня производит сыр из одной единицы молока"""
        self.warehouse.accept({Product.MILK: 1})
        factory = CheeseFactory(self.warehouse)
        self.assertTrue(factory.start())
        self.assertEqual(self.warehouse.stock[Product.MILK], 0)
        factory.update(18)
        self.assertTrue(factory.collect())
        self.assertEqual(self.warehouse.stock[Product.CHEESE], 1)
        self.assertEqual(factory.produced, 1)
        self.assertFalse(factory.is_busy)

    def test_upgrade_does_not_change_active_batch(self):
        warehouse = Warehouse(capacity=5)
        factory = CheeseFactory(warehouse)
        warehouse.accept({Product.MILK: 3})
        self.assertFalse(factory.start(2))
        self.assertTrue(factory.start(1))
        self.assertTrue(factory.upgrade())
        factory.update(18)
        self.assertTrue(factory.collect())
        self.assertEqual(warehouse.stock[Product.CHEESE], 1)

        self.assertTrue(factory.start(2))
        warehouse.accept({Product.EGG: 3})
        factory.update(18)
        self.assertFalse(factory.collect())
        self.assertEqual(factory.batch_size, 2)
        warehouse.take({Product.EGG: 1})
        self.assertTrue(factory.collect())
        self.assertFalse(factory.collect())
        self.assertEqual(warehouse.stock[Product.CHEESE], 3)

    def test_upgraded_factory_can_start_with_one_unit(self):
        factory = Bakery(self.warehouse)
        self.assertTrue(factory.upgrade())
        self.warehouse.accept({Product.EGG: 1})
        self.assertTrue(factory.start())
        self.assertEqual(factory.batch_size, 1)
        factory.update(12)
        self.assertEqual(factory.release_batch(), (Product.PASTRY, 1))
        self.assertIsNone(factory.release_batch())


if __name__ == '__main__':
    unittest.main()


