import unittest

from farm.pasture import WELL_CAPACITY, WELL_UPGRADED_CAPACITY, Well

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

if __name__ == "__main__":
    unittest.main()