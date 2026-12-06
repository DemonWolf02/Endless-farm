import unittest

from farm.animals import EAT_DISTANCE, Animal,  Chicken, Cow
from farm.pasture import Pasture
from farm.products import Product


class AnimalHungerTestCase(unittest.TestCase):  # Тесты голода и еды
    def setUp(self):
        self.pasture = Pasture((0, 0, 1000, 1000))
        self.animal = Animal((0, 0))

    def test_new_animal_is_hungry(self):  # Новое животное голодное
        self.assertTrue(self.animal.is_hungry)

    def test_feed_makes_animal_full(self):  # Кормление делает сытым
        self.animal.feed()
        self.assertFalse(self.animal.is_hungry)
        self.assertEqual(self.animal.satiety, Animal.satiety_duration)

    def test_satiety_runs_out(self):  # Сытость заканчивается со временем
        self.animal.feed()
        self.animal.update(Animal.satiety_duration - 1, self.pasture)
        self.assertFalse(self.animal.is_hungry)
        self.animal.update(1, self.pasture)
        self.assertTrue(self.animal.is_hungry)

    def test_hungry_without_grass_stays(self):  # Без травы голодное стоит на месте
        self.animal.update(5, self.pasture)
        self.assertEqual(self.animal.position, (0, 0))
        self.assertTrue(self.animal.is_hungry)

    def test_eats_grass_when_arrives(self):  # Дошло до травы — съело и насытилось
        grass = self.pasture.water((10, 0))
        self.animal.update(1, self.pasture)  # шаг 40 покрывает 10
        self.assertFalse(grass.is_alive)
        self.assertFalse(self.animal.is_hungry)
        self.assertEqual(self.animal.position, (10, 0))

    def test_full_animal_does_not_eat(self):  # Сытое животное траву не трогает
        grass = self.pasture.water((10, 0))
        self.animal.feed()
        self.animal.update(1, self.pasture)
        self.assertTrue(grass.is_alive)
        self.assertEqual(self.animal.position, (0, 0))


class AnimalMovementTestCase(unittest.TestCase):  # Тесты движения
    def setUp(self):
        self.pasture = Pasture((0, 0, 1000, 1000))
        self.animal = Animal((0, 0))

    def test_moves_straight_towards_grass(self):  # Идёт по прямой на speed * dt
        self.pasture.water((300, 400))  # расстояние 500
        self.animal.update(1, self.pasture)
        x, y = self.animal.position
        self.assertAlmostEqual(x, 24.0)  # 40 * 3/5
        self.assertAlmostEqual(y, 32.0)  # 40 * 4/5

    def test_does_not_eat_before_arrival(self):  # Пока не дошло, траву не ест
        grass = self.pasture.water((300, 400))
        self.animal.update(1, self.pasture)
        self.assertTrue(grass.is_alive)
        self.assertTrue(self.animal.is_hungry)

    def test_reaches_grass_over_time(self):  # За несколько тиков добирается
        grass = self.pasture.water((300, 400))
        for _ in range(20):
            self.animal.update(1, self.pasture)
        self.assertFalse(grass.is_alive)
        self.assertFalse(self.animal.is_hungry)

    def test_goes_to_nearest_grass(self):  # Выбирает ближайшую траву
        self.pasture.water((900, 900))
        near = self.pasture.water((100, 0))
        for _ in range(3):
            self.animal.update(1, self.pasture)
        self.assertFalse(near.is_alive)

    def test_switches_when_grass_disappears(self):  # Пучок исчез — идёт к следующему
        near = self.pasture.water((200, 0))
        far = self.pasture.water((0, 400))
        self.animal.update(1, self.pasture)
        near.consume()  # съело другое животное
        for _ in range(20):
            self.animal.update(1, self.pasture)
        self.assertFalse(far.is_alive)

    def test_eat_distance_allows_close_enough(self):  # Достаточно подойти на EAT_DISTANCE
        grass = self.pasture.water((EAT_DISTANCE, 0))
        self.animal.update(0.01, self.pasture)  # шаг 0.4, но уже в зоне
        self.assertFalse(grass.is_alive)


class ProductionTestCase(unittest.TestCase):  # Тесты производства
    def setUp(self):
        self.pasture = Pasture((0, 0, 1000, 1000))

    def test_chicken_and_cow_products(self):  # Наследники задают продукт и интервал
        self.assertEqual(Chicken.product, Product.EGG)
        self.assertEqual(Cow.product, Product.MILK)
        self.assertEqual(Chicken((0, 0)).production_timer, Chicken.produce_interval)
        self.assertEqual(Cow((0, 0)).production_timer, Cow.produce_interval)

    def test_fed_chicken_lays_egg_on_field(self):  # Сытая курица оставляет яйцо
        hen = Chicken((50, 60))
        hen.feed()
        hen.update(Chicken.produce_interval, self.pasture)
        self.assertEqual(len(self.pasture.products), 1)
        egg = self.pasture.products[0]
        self.assertEqual(egg.product, Product.EGG)
        self.assertEqual(egg.position, (50, 60))

    def test_fed_cow_gives_milk(self):  # Сытая корова даёт молоко
        cow = Cow((10, 10))
        cow.feed()
        cow.update(Cow.produce_interval, self.pasture)
        self.assertEqual(self.pasture.products[0].product, Product.MILK)

    def test_no_product_before_interval(self):  # До конца интервала продукта нет
        hen = Chicken((0, 0))
        hen.feed()
        hen.update(Chicken.produce_interval - 1, self.pasture)
        self.assertEqual(self.pasture.products, [])

    def test_hungry_animal_does_not_produce(self):  # Голодное животное не производит
        hen = Chicken((0, 0))
        for _ in range(100):
            hen.update(1, self.pasture) 
        self.assertEqual(self.pasture.products, [])
        self.assertEqual(hen.production_timer, Chicken.produce_interval)

    def test_production_stops_when_hunger_comes(self):  # После голода производство встаёт
        hen = Chicken((0, 0))
        hen.feed()
        hen.update(Chicken.satiety_duration, self.pasture)  # сытость кончилась
        produced = len(self.pasture.products)
        self.assertEqual(produced, 2)  # 20 с сытости = два яйца
        hen.update(50, self.pasture)
        self.assertEqual(len(self.pasture.products), produced)

    def test_timer_restarts_after_product(self):  # Таймер перезапускается
        hen = Chicken((0, 0))
        hen.feed()
        hen.update(Chicken.produce_interval, self.pasture)
        self.assertEqual(hen.production_timer, Chicken.produce_interval)

    def test_progress_kept_while_hungry(self):  # Прогресс сохраняется на время голода
        class ShortFed(Chicken):
            satiety_duration = 5.0
            produce_interval = 10.0

        hen = ShortFed((0, 0))
        hen.feed()
        hen.update(5, self.pasture)  # сытость кончилась, прошла половина цикла
        self.assertTrue(hen.is_hungry)
        self.assertEqual(hen.production_timer, 5.0)
        hen.update(30, self.pasture)  # голодное: ничего не меняется
        self.assertEqual(hen.production_timer, 5.0)
        self.assertEqual(self.pasture.products, [])
        hen.feed()
        hen.update(5, self.pasture)  # дорабатывает оставшуюся половину
        self.assertEqual(len(self.pasture.products), 1)

    def test_base_animal_produces_nothing(self):  # Базовый Animal продукта не имеет
        animal = Animal((0, 0))
        animal.feed()
        animal.update(100, self.pasture)
        self.assertEqual(self.pasture.products, [])

    def test_full_cycle_water_to_egg(self):  # Полив -> еда -> яйцо
        self.pasture.water((20, 0))
        hen = Chicken((0, 0))
        hen.update(1, self.pasture)
        self.assertFalse(hen.is_hungry)
        hen.update(Chicken.produce_interval, self.pasture)
        self.assertEqual(len(self.pasture.products), 1)


if __name__ == "__main__":
    unittest.main()