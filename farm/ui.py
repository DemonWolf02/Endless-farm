"""Интерфейс игры «Бесконечная ферма»."""

import pygame

from farm.economy import ANIMAL_PRICES
from farm.game import ANIMAL_TYPES, FarmGame
from farm.sprites import SPRITES_DIR, load_sprite
from farm.products import Product


WINDOW_SIZE = (960, 600)
FPS = 60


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
        }

        well_sprite = load_sprite("well.png", height=72)
        well_rect = well_sprite.get_rect(midbottom=(480, 140))
        water_bar = pygame.Rect(well_rect.right + 8, well_rect.top + 8, 12, 56)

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
        factory_signs = (
            (bakery_sign_rect, bakery_label),
            (cheese_sign_rect, cheese_label),
        )

        warehouse_sprite = load_sprite("warehouse.png", height=100)
        warehouse_rect = warehouse_sprite.get_rect(midbottom=(385, 574))
        warehouse_panel = pygame.Rect(300, 382, 170, 88)
        warehouse_open = False

        truck_sprite = load_sprite("truck.png", height=68)
        truck_rect = truck_sprite.get_rect(midbottom=(550, 574))

        main_tuft = load_sprite("grass.png", height=26)
        side_tuft = pygame.transform.scale(main_tuft, (19, 20))
        grass_sprite = pygame.Surface((54, 44), pygame.SRCALPHA)

        # Задний ряд.
        grass_sprite.blit(side_tuft, (8, 0))
        grass_sprite.blit(side_tuft, (28, 7))

        # Передний ряд перекрывает основания задних пучков.
        grass_sprite.blit(side_tuft, (0, 18))
        grass_sprite.blit(side_tuft, (35, 22))
        grass_sprite.blit(main_tuft, (14, 18))

        running = True
        while running:
            dt = clock.tick(FPS) / 1000.0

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
                    else:
                        for kind, button in animal_buttons.items():
                            if button.collidepoint(event.pos):
                                game.buy_animal(kind)
                                break
                        else:
                            game.interact_at(event.pos)

            game.update(dt)
            screen.blit(background, (0, 0))

            grass_patches = sorted(
                game.pasture.grass,
                key=lambda patch: patch.position[1],
            )
            for patch in grass_patches:
                if patch.is_alive:
                    grass_rect = grass_sprite.get_rect(center=patch.position)
                    screen.blit(grass_sprite, grass_rect)

            well = game.pasture.well
            for animal in sorted(game.animals, key=lambda animal: animal.position[1]):
                sprite = animal_sprites[animal.kind]
                x, y = animal.position
                animal_rect = sprite.get_rect(midbottom=(round(x), round(y)))
                screen.blit(sprite, animal_rect)

            for item in game.pasture.products:
                if item.is_alive:
                    sprite = field_product_sprites[item.product]
                    x, y = item.position
                    item_rect = sprite.get_rect(center=(round(x), round(y)))
                    screen.blit(sprite, item_rect)

            screen.blit(well_sprite, well_rect)
            screen.blit(bakery_sprite, bakery_rect)
            screen.blit(cheese_factory_sprite, cheese_factory_rect)

            for sign_rect, label in factory_signs:
                screen.blit(sign_sprite, sign_rect)
                label_rect = label.get_rect(
                    center=(sign_rect.centerx, sign_rect.top + 14)
                )
                screen.blit(label, label_rect)

            screen.blit(warehouse_sprite, warehouse_rect)
            screen.blit(truck_sprite, truck_rect)

            pygame.draw.rect(screen, (63, 47, 36), water_bar)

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