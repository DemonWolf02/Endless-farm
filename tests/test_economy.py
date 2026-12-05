import unittest

from farm.economy import start_budget


class StartBudgetTestCase(unittest.TestCase): # Тесты сложностей
    def test_easy(self):
        self.assertEqual(start_budget("easy"), 300)

    def test_normal(self):
        self.assertEqual(start_budget("normal"), 200)

    def test_hard(self):
        self.assertEqual(start_budget("hard"), 100)

    def test_unknown_difficulty_falls_back_to_normal(self): # Неизвестная сложность не ломает игру
        self.assertEqual(start_budget("nightmare"), start_budget("normal"))


if __name__ == "__main__":
    unittest.main()