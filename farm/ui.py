"""Интерфейс игры «Бесконечная ферма»."""

import pygame

from farm.economy import (
    ANIMAL_PRICES, ANIMAL_SELL_PRICES, FACTORY_PRICES, SELL_PRICES,
    UPGRADE_PRICES, WATER_PRICE,
)
from farm.factories import MAX_FACTORY_LEVEL
from farm.game import ANIMAL_TYPES, FarmGame
from farm.pasture import MAX_WELL_LEVEL
from farm.warehouse import MAX_LEVEL as MAX_WAREHOUSE_LEVEL
from farm.sprites import SPRITES_DIR, load_sprite
from farm.products import Product


WINDOW_SIZE = (960, 600)
FPS = 60
PRODUCT_BLINK_SECONDS = 5.0
GRASS_DRY_SECONDS = 6.0
STARVATION_WARNING_SECONDS = 10.0
HIGHLIGHT_SECONDS = 0.65
SPRITE_FACES_RIGHT = {"chicken": True, "cow": False}


def run(game: FarmGame) -> None:
    """Открыть игровое окно и обрабатывать действия игрока."""
    pygame.init()
    try:
        screen = pygame.display.set_mode(WINDOW_SIZE)
        background_path = SPRITES_DIR.parent / "background.png"
        background = pygame.image.load(str(background_path)).convert()
        background = pygame.transform.scale(background, WINDOW_SIZE)
        pygame.display.set_caption(f"Бесконечная ферма — {game.player}")
        clock = pygame.time.Clock()
        hud_font = pygame.font.SysFont("arial", 18, bold=True)
        hud_text_color = (64, 34, 20)
        hud_border_color = (103, 56, 27)
        hud_background = (248, 215, 153)

        # Кнопки покупки животных и счётчик монет.
        coin_icon = load_sprite("coin.png", height=24)
        balance_rect = pygame.Rect(352, 12, 118, 46)
        animal_buttons = {
            "chicken": pygame.Rect(16, 12, 160, 46),
            "cow": pygame.Rect(184, 12, 160, 46),
        }
        animal_icons = {
            kind: load_sprite(f"{kind}.png", height=28)
            for kind in animal_buttons
        }
        animal_labels = {
            kind: hud_font.render(
                f"{ANIMAL_TYPES[kind].title} · {ANIMAL_PRICES[kind]}",
                True,
                hud_text_color,
            )
            for kind in animal_buttons
        }
        animal_sprites = {
            "chicken": load_sprite("chicken.png", height=34),
            "cow": load_sprite("cow.png", height=46),
        }

        mirrored_animals = {
            kind: pygame.transform.flip(sprite, True, False)
            for kind, sprite in animal_sprites.items()
        }
        animal_directions = {}

        # Обычные и затемнённые спрайты для мерцания товаров перед исчезновением.
        field_product_sprites = {
            Product.EGG: load_sprite("egg.png", height=22),
            Product.MILK: load_sprite("milk.png", height=24),
            Product.PASTRY: load_sprite("bread.png", height=24),
            Product.CHEESE: load_sprite("cheese.png", height=24),
        }

        dim_product_sprites = {
            product: sprite.copy() for product, sprite in field_product_sprites.items()
        }
        for sprite in dim_product_sprites.values():
            sprite.set_alpha(95)

        # Колодец, индикатор воды и кнопка улучшения.
        well_sprite = load_sprite("well.png", height=72)
        well_rect = well_sprite.get_rect(midbottom=(480, 140))

        well_upgrade_button = pygame.Rect(well_rect.left - 86, well_rect.centery - 14, 80, 27)

        water_bar = pygame.Rect(well_rect.right + 8, well_rect.top + 8, 12, 56)
        well_price_rect = pygame.Rect(water_bar.right + 8, well_rect.centery - 14, 64, 28)
        well_coin = load_sprite("coin.png", height=16)
        well_price_label = hud_font.render(str(WATER_PRICE), True, hud_text_color)
        well_flash = 0.0
        warehouse_flash = 0.0

        # Заводы, их таблички и кнопки покупки и улучшения.
        bakery_sprite = load_sprite("bakery.png", height=100)
        bakery_rect = bakery_sprite.get_rect(midbottom=(92, 320))

        cheese_factory_sprite = load_sprite("cheese_factory.png", height=100)
        cheese_factory_rect = cheese_factory_sprite.get_rect(midbottom=(868, 320))

        sign_sprite = load_sprite("factory_sign.png", height=40)
        bakery_sign_rect = sign_sprite.get_rect(midbottom=(92, 360))
        cheese_sign_rect = sign_sprite.get_rect(midbottom=(868, 360))

        sign_font = pygame.font.SysFont("arial", 16, bold=True)
        sign_text_color = (64, 34, 20)
        bakery_label = sign_font.render("Пекарня", True, sign_text_color)
        cheese_label = sign_font.render("Сыроварня", True, sign_text_color)

        factory_views = {
            "bakery": (bakery_sprite, bakery_rect, bakery_sign_rect, bakery_label),
            "cheese_factory": (
                cheese_factory_sprite, cheese_factory_rect, cheese_sign_rect, cheese_label
            ),
        }
        upgrade_arrow = load_sprite("upgrade_arrow.png", height=20)
        factory_buttons = {
            kind: pygame.Rect(rect.centerx - 40, rect.top - 33, 80, 27)
            for kind, (_, rect, _, _) in factory_views.items()
        }

        def handle_factory_click(position: tuple[int, int]) -> bool:
            for kind, (_, rect, sign_rect, _) in factory_views.items():
                factory = game.factories.get(kind)
                if factory_buttons[kind].collidepoint(position):
                    if factory is None:
                        game.buy_factory(kind)
                    elif factory.level < MAX_FACTORY_LEVEL:
                        game.upgrade_factory(kind)
                    else:
                        continue
                    return True

                if factory is not None and (
                        rect.collidepoint(position) or sign_rect.collidepoint(position)
                ):
                    factory.start()
                    return True
            return False

        warehouse_sprite = load_sprite("warehouse.png", height=100)
        warehouse_rect = warehouse_sprite.get_rect(midbottom=(385, 574))
        warehouse_upgrade_button = pygame.Rect(
            warehouse_rect.left - 86, warehouse_rect.bottom - 34, 80, 27,
        )

        truck = game.truck
        truck_sprite = load_sprite("truck.png", height=68)
        truck_rect = truck_sprite.get_rect(midbottom=(550, 574))
        truck_upgrade_button = pygame.Rect(truck_rect.right + 6, truck_rect.bottom - 34, 80, 27)

        # Миникарта показывает путь машины между фермой и рынком.
        route_truck = load_sprite("truck.png", height=20)
        route_truck_outbound = pygame.transform.flip(route_truck, True, False)
        route_market = load_sprite("market.png", height=26)
        route_panel = pygame.Rect(688, 12, 256, 46)
        route_start_x, route_end_x, route_y = 720, 898, 35

        # Окно погрузки. У каждого товара и животного есть строка и две кнопки.
        shipping_panel = pygame.Rect(243, 126, 474, 375)
        shipping_close = pygame.Rect(678, 139, 25, 26)
        send_button = pygame.Rect(556, 454, 147, 30)
        shipping_labels = {
            Product.EGG: "Яйца", Product.MILK: "Молоко",
            Product.PASTRY: "Хлеб", Product.CHEESE: "Сыр",
            "chicken": "Куры", "cow": "Коровы",
        }
        shipping_icons = {**field_product_sprites, **animal_icons}
        shipping_prices = {**SELL_PRICES, **ANIMAL_SELL_PRICES}
        cargo_rows = {}
        for index, item in enumerate(shipping_labels):
            row = pygame.Rect(259, 212 + index * 39, 444, 33)
            minus = pygame.Rect(row.right - 120, row.top + 3, 31, 27)
            plus = pygame.Rect(row.right - 38, row.top + 3, 31, 27)
            cargo_rows[item] = row, minus, plus
        shipping_shade = pygame.Surface(WINDOW_SIZE, pygame.SRCALPHA)
        shipping_shade.fill((36, 24, 16, 105))
        shipping_open = False
        selected_cargo: dict[Product | str, int] = {}

        # Окно показывает товары со склада и животных, которые сейчас на ферме.
        def shipping_stock() -> dict[Product | str, int]:
            stock: dict[Product | str, int] = dict(game.warehouse.stock)
            for kind in ANIMAL_TYPES:
                stock[kind] = 0
            for animal in game.animals:
                stock[animal.kind] += 1
            return stock

        def close_shipping_on_click(position: tuple[int, int]) -> bool:
            if shipping_close.collidepoint(position) or not shipping_panel.collidepoint(position):
                return True
            if send_button.collidepoint(position):
                products = {}
                animals = {}
                for item, count in selected_cargo.items():
                    if isinstance(item, Product):
                        products[item] = count
                    else:
                        animals[item] = count
                return game.send_truck(cargo=products, animals=animals)

            stock = shipping_stock()
            cargo_total = sum(selected_cargo.values())
            for item, (_, minus, plus) in cargo_rows.items():
                amount = selected_cargo.get(item, 0)
                if minus.collidepoint(position) and amount:
                    if amount == 1:
                        del selected_cargo[item]
                    else:
                        selected_cargo[item] = amount - 1
                    break
                if (
                    plus.collidepoint(position) and not truck.is_traveling
                    and amount < stock[item] and cargo_total < truck.capacity
                ):
                    selected_cargo[item] = amount + 1
                    break
            return False

        def draw_shipping_text(text: str, position: tuple[int, int]) -> None:
            screen.blit(hud_font.render(text, True, hud_text_color), position)

        def draw_button(
                rect: pygame.Rect, text: str, enabled: bool = True,
                *, icon: pygame.Surface | None = None,
        ) -> None:
            color = (232, 179, 105) if enabled else (194, 179, 150)
            pygame.draw.rect(screen, color, rect, border_radius=6)
            pygame.draw.rect(screen, hud_border_color, rect, width=1, border_radius=6)
            label = hud_font.render(text, True, hud_text_color)
            if icon is None:
                screen.blit(label, label.get_rect(center=rect.center))
            else:
                icon_rect = icon.get_rect(midleft=(rect.left + 5, rect.centery))
                screen.blit(icon, icon_rect)
                price_rect = label.get_rect(midright=(rect.right - 7, rect.centery))
                screen.blit(label, price_rect)

        def draw_upgrade(rect: pygame.Rect, kind: str) -> None:
            price = UPGRADE_PRICES[kind]
            draw_button(rect, str(price), game.economy.balance >= price, icon=upgrade_arrow)

        hunger_icon = load_sprite("grass.png", height=16)

        # Оба вида травы собираются из пучков в одинаковых позициях.
        def make_grass_sprite(filename: str) -> pygame.Surface:
            main_tuft = load_sprite(filename, height=26)
            side_tuft = pygame.transform.scale(main_tuft, (19, 20))
            sprite = pygame.Surface((54, 44), pygame.SRCALPHA)
            for position in ((8, 0), (28, 7), (0, 18), (35, 22)):
                sprite.blit(side_tuft, position)
            sprite.blit(main_tuft, (14, 18))
            return sprite

        grass_sprite = make_grass_sprite("grass.png")
        dry_grass_sprite = make_grass_sprite("grass_dry.png")

        while True:
            dt = clock.tick(FPS) / 1000.0
            well_flash = max(0.0, well_flash - dt)
            warehouse_flash = max(0.0, warehouse_flash - dt)

            # Сначала обрабатываем ввод. Пока открыта погрузка, клики идут в неё.
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return

                left_click = event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                if shipping_open:
                    if left_click and close_shipping_on_click(event.pos):
                        shipping_open = False
                    if not shipping_open:
                        selected_cargo.clear()
                    continue

                if not left_click:
                    continue

                if well_rect.collidepoint(event.pos):
                    game.refill_well()
                elif (
                    game.pasture.well.level < MAX_WELL_LEVEL
                    and well_upgrade_button.collidepoint(event.pos)
                ):
                    game.upgrade_well()
                elif (
                    game.warehouse.level < MAX_WAREHOUSE_LEVEL
                    and warehouse_upgrade_button.collidepoint(event.pos)
                ):
                    game.upgrade_warehouse()
                elif truck.can_upgrade and truck_upgrade_button.collidepoint(event.pos):
                    game.upgrade_truck()
                elif warehouse_rect.collidepoint(event.pos) or (
                        not truck.is_traveling and truck_rect.collidepoint(event.pos)
                ):
                    shipping_open = True
                elif handle_factory_click(event.pos):
                    continue
                else:
                    for kind, button in animal_buttons.items():
                        if button.collidepoint(event.pos):
                            game.buy_animal(kind)
                            break
                    else:
                        pasture = game.pasture
                        well_was_empty = not pasture.well.has_water()
                        result = game.interact_at(event.pos)
                        if result is False:
                            warehouse_flash = HIGHLIGHT_SECONDS
                        elif (
                            result is None and well_was_empty
                            and pasture.can_plant_grass(event.pos)
                        ):
                            well_flash = HIGHLIGHT_SECONDS

            # Сохраняем позиции перед обновлением, чтобы определить направление движения.
            previous_positions = {animal: animal.position for animal in game.animals}
            game.update(dt)
            animal_directions = {
                animal: animal_directions[animal]
                for animal in game.animals if animal in animal_directions
            }
            screen.blit(background, (0, 0))

            # Трава ниже на экране перекрывает траву выше.
            grass_patches = sorted(
                game.pasture.grass,
                key=lambda patch: patch.position[1],
            )
            for patch in grass_patches:
                if patch.is_alive:
                    sprite = grass_sprite
                    if patch.remaining <= GRASS_DRY_SECONDS:
                        sprite = dry_grass_sprite
                    grass_rect = sprite.get_rect(center=patch.position)
                    screen.blit(sprite, grass_rect)

            well = game.pasture.well
            for animal in sorted(game.animals, key=lambda animal: animal.position[1]):
                x, y = animal.position
                previous_x, previous_y = previous_positions[animal]
                dx, dy = x - previous_x, y - previous_y
                if abs(dx) > max(0.001, abs(dy) * 0.2):
                    animal_directions[animal] = dx > 0

                default_direction = SPRITE_FACES_RIGHT[animal.kind]
                facing_right = animal_directions.get(animal, default_direction)
                sprites = animal_sprites if facing_right == default_direction else mirrored_animals
                sprite = sprites[animal.kind]
                animal_rect = sprite.get_rect(midbottom=(round(x), round(y)))
                screen.blit(sprite, animal_rect)

                if animal.is_hungry:
                    icon_rect = hunger_icon.get_rect(midbottom=(animal_rect.centerx, animal_rect.top - 5))
                    urgent = animal.time_before_starvation <= STARVATION_WARNING_SECONDS
                    badge_color = (246, 145, 110) if urgent else hud_background
                    pygame.draw.ellipse(screen, badge_color, icon_rect.inflate(10, 6))
                    pygame.draw.ellipse(screen, hud_border_color, icon_rect.inflate(10, 6), width=1)
                    screen.blit(hunger_icon, icon_rect)

            for item in game.pasture.products:
                if item.is_alive:
                    sprite = field_product_sprites[item.product]
                    if item.remaining <= PRODUCT_BLINK_SECONDS and int(item.remaining * 4) % 2:
                        sprite = dim_product_sprites[item.product]
                    x, y = item.position
                    item_rect = sprite.get_rect(center=(round(x), round(y)))
                    screen.blit(sprite, item_rect)

            screen.blit(well_sprite, well_rect)
            if well.level < MAX_WELL_LEVEL:
                draw_upgrade(well_upgrade_button, "well")

            for kind, (sprite, rect, sign_rect, label) in factory_views.items():
                factory = game.factories.get(kind)
                if factory is not None:
                    screen.blit(sprite, rect)

                screen.blit(sign_sprite, sign_rect)
                label_rect = label.get_rect(center=(sign_rect.centerx, sign_rect.top + 14))
                screen.blit(label, label_rect)

                button = factory_buttons[kind]
                if factory is None:
                    price = FACTORY_PRICES[kind]
                    draw_button(button, f"+ {price}", game.economy.balance >= price)
                elif factory.level < MAX_FACTORY_LEVEL:
                    draw_upgrade(button, kind)

                if factory is not None and factory.is_busy:
                    bar = pygame.Rect(sign_rect.centerx - 29, sign_rect.bottom + 5, 58, 8)
                    pygame.draw.rect(screen, hud_border_color, bar)
                    fill = bar.inflate(-4, -4)
                    fill.width = round(fill.width * factory.progress)
                    pygame.draw.rect(screen, (133, 192, 83), fill)

            pygame.draw.rect(screen, (63, 47, 36), water_bar)
            screen.blit(warehouse_sprite, warehouse_rect)
            if game.warehouse.level < MAX_WAREHOUSE_LEVEL:
                draw_upgrade(warehouse_upgrade_button, "warehouse")
            if not truck.is_traveling:
                screen.blit(truck_sprite, truck_rect)
                if truck.can_upgrade:
                    draw_upgrade(truck_upgrade_button, "truck")
            if warehouse_flash > 0:
                pygame.draw.rect(
                    screen, (255, 195, 43), warehouse_rect.inflate(10, 10), width=3, border_radius=6
                )

            fill_height = round(water_bar.height * well.water / well.capacity)
            if fill_height > 0:
                fill_rect = pygame.Rect(
                    water_bar.left,
                    water_bar.bottom - fill_height,
                    water_bar.width,
                    fill_height,
                )
                pygame.draw.rect(screen, (47, 181, 218), fill_rect)

            pygame.draw.rect(screen, (34, 26, 19), water_bar, width=2)
            can_refill = well.water < well.capacity and game.economy.balance >= WATER_PRICE
            well_price_color = hud_background if can_refill else (194, 179, 150)
            pygame.draw.rect(screen, well_price_color, well_price_rect, border_radius=6)
            pygame.draw.rect(
                screen, hud_border_color, well_price_rect, width=2, border_radius=6
            )
            screen.blit(
                well_coin,
                well_coin.get_rect(center=(well_price_rect.left + 15, well_price_rect.centery)),
            )
            screen.blit(
                well_price_label,
                well_price_label.get_rect(center=(well_price_rect.left + 43, well_price_rect.centery)),
            )

            if well_flash > 0:
                pygame.draw.rect(
                    screen, (255, 195, 43), well_rect.inflate(10, 10), width=3, border_radius=6
                )

            for kind, button in animal_buttons.items():
                affordable = game.economy.balance >= ANIMAL_PRICES[kind]
                button_color = hud_background if affordable else (194, 179, 150)
                pygame.draw.rect(screen, button_color, button, border_radius=6)
                pygame.draw.rect(
                    screen, hud_border_color, button, width=2, border_radius=6
                )

                icon = animal_icons[kind]
                label = animal_labels[kind]
                icon_rect = icon.get_rect(midleft=(button.left + 8, button.centery))
                label_rect = label.get_rect(midleft=(button.left + 54, button.centery))
                screen.blit(icon, icon_rect)
                screen.blit(label, label_rect)

            balance_label = hud_font.render(
                str(game.economy.balance), True, hud_text_color
            )
            pygame.draw.rect(screen, hud_background, balance_rect, border_radius=6)
            pygame.draw.rect(
                screen, hud_border_color, balance_rect, width=2, border_radius=6
            )
            screen.blit(
                coin_icon,
                coin_icon.get_rect(center=(374, balance_rect.centery)),
            )
            screen.blit(
                balance_label,
                balance_label.get_rect(midleft=(394, balance_rect.centery)),
            )

            pygame.draw.rect(screen, hud_background, route_panel, border_radius=6)
            pygame.draw.rect(
                screen, hud_border_color, route_panel, width=2, border_radius=6
            )
            pygame.draw.line(
                screen,
                hud_border_color,
                (route_start_x, route_y),
                (route_end_x, route_y),
                width=4,
            )
            trip_progress = truck.progress
            # К середине рейса машина доезжает до рынка, затем едет обратно.
            route_position = 1.0 - abs(2.0 * trip_progress - 1.0)
            truck_x = round(
                route_start_x + (route_end_x - route_start_x) * route_position
            )
            truck_icon = route_truck_outbound if truck.is_traveling and trip_progress < 0.5 else route_truck
            screen.blit(truck_icon, truck_icon.get_rect(center=(truck_x, route_y)))
            screen.blit(route_market, route_market.get_rect(center=(928, route_y)))

            # Окно погрузки рисуется поверх фермы и верхней панели.
            if shipping_open:
                screen.blit(shipping_shade, (0, 0))
                pygame.draw.rect(screen, hud_border_color, shipping_panel, border_radius=10)
                pygame.draw.rect(
                    screen, hud_background, shipping_panel.inflate(-6, -6), border_radius=8
                )
                warehouse = game.warehouse
                draw_shipping_text("Склад и погрузка", (259, 143))
                stock_label = hud_font.render(
                    f"{warehouse.total()}/{warehouse.capacity} мест · ур. "
                    f"{warehouse.level + 1}/{MAX_WAREHOUSE_LEVEL + 1}",
                    True, hud_text_color,
                )
                screen.blit(stock_label, stock_label.get_rect(midright=(667, 152)))
                draw_button(shipping_close, "×")
                draw_shipping_text("В наличии", (436, 184))
                draw_shipping_text("В машине", (583, 184))

                stock = shipping_stock()
                # Уменьшаем выбранное количество, если товара или животных стало меньше.
                selected_cargo = {
                    item: min(amount, stock[item])
                    for item, amount in selected_cargo.items() if stock[item] > 0
                }
                cargo_total = sum(selected_cargo.values())
                for item, (row, minus, plus) in cargo_rows.items():
                    pygame.draw.rect(screen, (255, 233, 185), row, border_radius=5)
                    icon = shipping_icons[item]
                    screen.blit(icon, icon.get_rect(center=(row.left + 20, row.centery)))
                    draw_shipping_text(shipping_labels[item], (row.left + 42, row.top + 6))
                    draw_shipping_text(str(stock[item]), (470, row.top + 6))
                    quantity = selected_cargo.get(item, 0)
                    draw_shipping_text(str(quantity), (622, row.top + 6))
                    draw_button(minus, "−", quantity > 0)
                    can_add = (
                        not truck.is_traveling and quantity < stock[item]
                        and cargo_total < truck.capacity
                    )
                    draw_button(plus, "+", can_add)

                revenue = sum(shipping_prices[item] * amount for item, amount in selected_cargo.items())
                draw_shipping_text(f"{cargo_total}/{truck.capacity} мест · {revenue} монет", (259, 460))
                send_text = "В рейсе" if truck.is_traveling else "Отправить"
                draw_button(send_button, send_text, not truck.is_traveling and cargo_total > 0)

            else:
                cursor = pygame.mouse.get_pos()
                for kind, (_, rect, _, _) in factory_views.items():
                    factory = game.factories.get(kind)
                    if factory is None or not rect.collidepoint(cursor) or factory.is_busy:
                        continue
                    if factory.can_start():
                        message = f"Клик для запуска · {factory.available_batch_size} шт."
                    else:
                        source = shipping_labels[factory.recipe.source].lower()
                        message = f"Нужно сырьё: {source}"
                    hint = hud_font.render(message, True, hud_text_color)
                    hint_box = hint.get_rect(midtop=(rect.centerx, rect.bottom + 5)).inflate(16, 8)
                    hint_box.clamp_ip(screen.get_rect())
                    pygame.draw.rect(screen, hud_background, hint_box, border_radius=5)
                    pygame.draw.rect(screen, hud_border_color, hint_box, width=1, border_radius=5)
                    screen.blit(hint, hint.get_rect(center=hint_box.center))
                    break

            pygame.display.flip()
    finally:
        pygame.quit()
