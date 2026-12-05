import unittest

from farm.economy import Economy, start_budget


class StartBudgetTestCase(unittest.TestCase): # Тесты сложностей
    def test_easy(self):
        self.assertEqual(start_budget("easy"), 300)

    def test_normal(self):
        self.assertEqual(start_budget("normal"), 200)

    def test_hard(self):
        self.assertEqual(start_budget("hard"), 100)

    def test_unknown_difficulty_falls_back_to_normal(self): # Неизвестная сложность не ломает игру
        self.assertEqual(start_budget("nightmare"), start_budget("normal"))


class EconomyTestCase(unittest.TestCase): # Тесты экономики
    def test_initial_balance_depends_on_difficulty(self): # Стартовый баланс по сложности
        self.assertEqual(Economy("easy").balance, 300)
        self.assertEqual(Economy("normal").balance, 200)
        self.assertEqual(Economy("hard").balance, 100)

    def test_initial_revenue_is_zero(self): # Выручка на старте — ноль
        self.assertEqual(Economy("normal").revenue, 0)

    def test_spend_reduces_balance(self): # Списание при достаточном количестве средств -> баланс уменьшился
        e = Economy("normal")
        self.assertTrue(e.spend(50))
        self.assertEqual(e.balance, 150)

    def test_spend_returns_false_when_not_enough(self): # Списание при нехватке False, баланс не меняется
        e = Economy("normal")
        self.assertFalse(e.spend(9999))
        self.assertEqual(e.balance, 200)

    def test_earn_increases_balance_and_revenue(self): # earn() увеличивает и баланс, и выручку
        e = Economy("normal")
        e.earn(30)
        self.assertEqual(e.balance, 230)
        self.assertEqual(e.revenue, 30)

    def test_revenue_not_affected_by_spend(self): # Трата баланса не трогает выручку
        e = Economy("normal")
        e.earn(100)
        e.spend(40)
        self.assertEqual(e.balance, 260)
        self.assertEqual(e.revenue, 100)

    def test_balance_not_affected_by_revenue_when_spending(self): # Трата выручки не съедает историю выручки
        e = Economy("normal")
        e.earn(50)
        e.spend(50)
        self.assertEqual(e.balance, 200)
        self.assertEqual(e.revenue, 50)


if __name__ == "__main__":
    unittest.main()