import unittest

from farm.economy import Economy
from farm.products import Product
from farm.truck import TRIP_SECONDS, Truck
from farm.warehouse import Warehouse


class TruckTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.truck = Truck()
        self.warehouse = Warehouse()
        self.assertTrue(self.warehouse.accept({Product.EGG: 12, Product.MILK: 2}))

    def test_denied_shipments_leave_stock_intact(self) -> None:
        stock = self.warehouse.stock
        self.assertFalse(self.truck.send(self.warehouse, cargo={Product.EGG: 10}, animals={"cow": 1}))
        self.assertFalse(self.truck.send(self.warehouse, cargo={Product.EGG: 2, Product.MILK: 3}))
        self.assertFalse(self.truck.send(self.warehouse, cargo={Product.EGG: 0}))
        self.assertFalse(self.truck.send(self.warehouse, cargo={}, animals={"unknown": 1}))
        self.assertEqual(self.warehouse.stock, stock)
        self.assertFalse(self.truck.is_traveling)

    def test_mixed_cargo_yields_revenue_once_on_return(self) -> None:
        self.assertTrue(self.truck.send(self.warehouse, cargo={Product.MILK: 2}, animals={"chicken": 1}))
        self.assertEqual(self.warehouse.stock[Product.MILK], 0)
        self.assertFalse(self.truck.send(self.warehouse, cargo={Product.EGG: 1}))
        self.assertEqual(self.warehouse.stock[Product.EGG], 12)

        economy = Economy("normal", initial_balance=0)
        economy.earn(self.truck.update(TRIP_SECONDS / 2))
        self.assertAlmostEqual(self.truck.progress, 0.5)
        self.assertEqual(economy.balance, 0)
        economy.earn(self.truck.update(TRIP_SECONDS / 2))
        self.assertFalse(self.truck.is_traveling)
        economy.earn(self.truck.update(TRIP_SECONDS))
        self.assertEqual(economy.balance, 130)
        self.assertEqual(economy.revenue, 130)

    def test_upgrade_is_available_once_and_only_when_idle(self) -> None:
        self.assertEqual(self.truck.capacity, 10)
        self.assertTrue(self.truck.send(self.warehouse))
        self.assertEqual(self.warehouse.total(), 4)
        self.assertFalse(self.truck.upgrade())
        self.truck.update(TRIP_SECONDS)
        self.assertTrue(self.truck.upgrade())
        self.assertEqual(self.truck.capacity, 20)
        self.assertFalse(self.truck.upgrade())
