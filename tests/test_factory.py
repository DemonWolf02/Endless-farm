import unittest
from farm.factories import Bakery, CheeseFactory
from farm.warehouse import Warehouse
from farm.products import Product
from tests.test_factory_manual import bakery


class TestFactory(unittest.TestCase):
    def setUp(self):
        """Создаёт склад перед каждым тестом"""
        self.warehouse = Warehouse(capacity=10)

    def test_bakery_start_with_resources(self):
        """Пекарня запускается, если на складе есть яйца"""
        self.warehouse.accept({Product.EGG: 2})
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
        self.warehouse.accept({Product.EGG: 2})
        bakery = Bakery(self.warehouse)
        bakery.start()
        self.assertEqual(self.warehouse.stock[Product.EGG], 0)

    def test_production_finishes(self):
        """После завершения таймера выпечка поступает на склад"""
        self.warehouse.accept({Product.EGG: 2})
        bakery = Bakery(self.warehouse)
        bakery.start()
        bakery.update(12)
        self.assertFalse(bakery.is_busy)
        self.assertEqual(self.warehouse.stock[Product.PASTRY], 1)
        self.assertEqual(bakery.produced, 1)

    def test_upgrade_reduces_production_time(self):
        """Улучшение ускоряет следующую партию"""
        bakery = Bakery(self.warehouse)
        self.assertEqual(bakery.duration(),12)
        self.assertTrue(bakery.upgrade())
        self.assertEqual(bakery.duration(),6)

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

if __name__ == '__main__':
    unittest.main()


