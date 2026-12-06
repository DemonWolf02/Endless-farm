"""Интерфейс игры «Бесконечная ферма»."""

import pygame

from farm.game import FarmGame
from farm.sprites import SPRITES_DIR, load_sprite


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
        pygame.display.set_caption("Бесконечная ферма")
        clock = pygame.time.Clock()
        font = pygame.font.SysFont("arial", 26)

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
                    else:
                        game.water_at(event.pos)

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
            status = f"{game.player}   Монеты: {game.economy.balance}"
            screen.blit(font.render(status, True, (255, 255, 255)), (20, 20))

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
            pygame.display.flip()
    finally:
        pygame.quit()