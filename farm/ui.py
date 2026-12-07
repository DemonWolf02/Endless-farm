"""Интерфейс игры «Бесконечная ферма»."""

import pygame

from farm.economy import ANIMAL_PRICES, FACTORY_PRICES, UPGRADE_PRICES, WATER_PRICE
from farm.factories import MAX_FACTORY_LEVEL
from farm.game import ANIMAL_TYPES, FarmGame
from farm.sprites import SPRITES_DIR, load_sprite
from farm.products import Product


WINDOW_SIZE = (960, 600)
FPS = 60
PRODUCT_BLINK_SECONDS = 5.0
GRASS_DRY_SECONDS = 6.0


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

        well_sprite = load_sprite("well.png", height=72)
        well_rect = well_sprite.get_rect(midbottom=(480, 140))
        water_bar = pygame.Rect(well_rect.right + 8, well_rect.top + 8, 12, 56)
        well_price_rect = pygame.Rect(water_bar.right + 8, well_rect.centery - 14, 64, 28)
        well_coin = load_sprite("coin.png", height=16)
        well_price_label = hud_font.render(str(WATER_PRICE), True, hud_text_color)
        well_flash = 0.0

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
        warehouse_panel = pygame.Rect(225, 382, 320, 88)
        warehouse_open = False

        truck_sprite = load_sprite("truck.png", height=68)
        truck_rect = truck_sprite.get_rect(midbottom=(550, 574))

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

        running = True
        while running:
            dt = clock.tick(FPS) / 1000.0
            well_flash = max(0.0, well_flash - dt)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if well_rect.collidepoint(event.pos):
                        game.refill_well()
                    elif warehouse_rect.collidepoint(event.pos):
                        warehouse_open = not warehouse_open
                    elif warehouse_open and warehouse_panel.collidepoint(event.pos):
                        continue
                    elif handle_factory_click(event.pos):
                        continue
                    else:
                        for kind, button in animal_buttons.items():
                            if button.collidepoint(event.pos):
                                game.buy_animal(kind)
                                break
                        else:
                            pasture = game.pasture
                            if (
                                    not pasture.well.has_water()
                                    and pasture.can_plant_grass(event.pos)
                                    and pasture.product_at(event.pos) is None
                            ):
                                well_flash = 0.65
                            game.interact_at(event.pos)

            game.update(dt)
            screen.blit(background, (0, 0))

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
                sprite = animal_sprites[animal.kind]
                x, y = animal.position
                animal_rect = sprite.get_rect(midbottom=(round(x), round(y)))
                screen.blit(sprite, animal_rect)

            for item in game.pasture.products:
                if item.is_alive:
                    sprite = field_product_sprites[item.product]
                    if item.remaining <= PRODUCT_BLINK_SECONDS and int(item.remaining * 4) % 2:
                        sprite = dim_product_sprites[item.product]
                    x, y = item.position
                    item_rect = sprite.get_rect(center=(round(x), round(y)))
                    screen.blit(sprite, item_rect)

            screen.blit(well_sprite, well_rect)

            for kind, (sprite, rect, sign_rect, label) in factory_views.items():
                factory = game.factories.get(kind)
                if factory is not None:
                    screen.blit(sprite, rect)

                screen.blit(sign_sprite, sign_rect)
                label_rect = label.get_rect(center=(sign_rect.centerx, sign_rect.top + 14))
                screen.blit(label, label_rect)

                button = factory_buttons[kind]
                if factory is None or factory.level < MAX_FACTORY_LEVEL:
                    price = FACTORY_PRICES[kind] if factory is None else UPGRADE_PRICES[kind]
                    button_color = (
                        hud_background if game.economy.balance >= price else (194, 179, 150)
                    )
                    pygame.draw.rect(screen, button_color, button, border_radius=6)
                    pygame.draw.rect(
                        screen, hud_border_color, button, width=2, border_radius=6
                    )
                    price_label = hud_font.render(str(price), True, hud_text_color)
                    if factory is None:
                        screen.blit(price_label, price_label.get_rect(center=button.center))
                    else:
                        arrow_rect = upgrade_arrow.get_rect(
                            midleft=(button.left + 5, button.centery)
                        )
                        screen.blit(upgrade_arrow, arrow_rect)
                        screen.blit(
                            price_label,
                            price_label.get_rect(midright=(button.right - 7, button.centery)),
                        )

                if factory is not None and factory.is_busy:
                    bar = pygame.Rect(sign_rect.centerx - 29, sign_rect.bottom + 5, 58, 8)
                    pygame.draw.rect(screen, hud_border_color, bar)
                    fill = bar.inflate(-4, -4)
                    fill.width = round(fill.width * factory.progress)
                    pygame.draw.rect(screen, (133, 192, 83), fill)

            pygame.draw.rect(screen, (63, 47, 36), water_bar)
            screen.blit(warehouse_sprite, warehouse_rect)
            screen.blit(truck_sprite, truck_rect)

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
            pygame.draw.rect(screen, hud_background, well_price_rect, border_radius=6)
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

            if warehouse_open:
                pygame.draw.rect(screen, hud_background, warehouse_panel, border_radius=6)
                pygame.draw.rect(
                    screen, hud_border_color, warehouse_panel, width=2, border_radius=6
                )

                warehouse = game.warehouse
                title = hud_font.render(
                    f"Склад: {warehouse.total()}/{warehouse.capacity}",
                    True,
                    hud_text_color,
                )
                screen.blit(title, (warehouse_panel.left + 12, warehouse_panel.top + 10))

                stock = warehouse.stock
                row_y = warehouse_panel.top + 59

                for index, (product, icon) in enumerate(field_product_sprites.items()):
                    x = warehouse_panel.left + 12 + index * 76
                    count = hud_font.render(str(stock[product]), True, hud_text_color)
                    screen.blit(icon, icon.get_rect(midleft=(x, row_y)))
                    screen.blit(count, count.get_rect(midleft=(x + 28, row_y)))

            pygame.display.flip()
    finally:
        pygame.quit()