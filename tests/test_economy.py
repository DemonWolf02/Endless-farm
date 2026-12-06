import unittest

from farm.economy import START_BUDGET, Economy, start_budget


class StartBudgetTestCase(unittest.TestCase): # Тесты сложностей
    def test_easy(self):
        self.assertEqual(start_budget("easy"), START_BUDGET["easy"])

    def test_normal(self):
        self.assertEqual(start_budget("normal"), START_BUDGET["normal"])

    def test_hard(self):
        self.assertEqual(start_budget("hard"), START_BUDGET["hard"])

    def test_unknown_difficulty_falls_back_to_normal(self): # Неизвестная сложность не ломает игру
        self.assertEqual(start_budget("nightmare"), start_budget("normal"))


class EconomyTestCase(unittest.TestCase): # Тесты экономики
    def test_initial_balance_depends_on_difficulty(self): # Стартовый баланс по сложности
        self.assertEqual(Economy("easy").balance, START_BUDGET["easy"])
        self.assertEqual(Economy("normal").balance, START_BUDGET["normal"])
        self.assertEqual(Economy("hard").balance, START_BUDGET["hard"])

    def test_initial_revenue_is_zero(self): # Выручка на старте — ноль
        self.assertEqual(Economy("normal").revenue, 0)

    def test_spend_reduces_balance(self): # Списание при достаточном количестве средств -> баланс уменьшился
        e = Economy("normal")
        initial_balance = e.balance

        self.assertTrue(e.spend(50))
        self.assertEqual(e.balance, initial_balance - 50)

    def test_spend_returns_false_when_not_enough(self): # Списание при нехватке False, баланс не меняется
        e = Economy("normal")
        initial_balance = e.balance

        self.assertFalse(e.spend(initial_balance + 1))
        self.assertEqual(e.balance, initial_balance)

    def test_earn_increases_balance_and_revenue(self): # earn() увеличивает и баланс, и выручку
        e = Economy("normal")
        initial_balance = e.balance

        e.earn(30)
        self.assertEqual(e.balance, initial_balance + 30)
        self.assertEqual(e.revenue, 30)

    def test_revenue_not_affected_by_spend(self): # Трата баланса не трогает выручку
        e = Economy("normal")
        initial_balance = e.balance

        e.earn(100)
        self.assertTrue(e.spend(40))
        self.assertEqual(e.balance, initial_balance + 60)
        self.assertEqual(e.revenue, 100)

    def test_balance_not_affected_by_revenue_when_spending(self): # Трата выручки не съедает историю выручки
        e = Economy("normal")
        initial_balance = e.balance

        e.earn(50)
        self.assertTrue(e.spend(50))
        self.assertEqual(e.balance, initial_balance)
        self.assertEqual(e.revenue, 50)


if __name__ == "__main__":
    unittest.main()