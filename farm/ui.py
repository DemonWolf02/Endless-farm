"""Интерфейс игры «Бесконечная ферма»."""

import pygame

from farm.game import FarmGame
from farm.economy import WATER_PRICE
from farm.sprites import load_sprite

WINDOW_SIZE = (960, 600)
BACKGROUND_COLOR = (100, 158, 85)
FPS = 60


def run(game: FarmGame) -> None:
    """Открыть игровое окно и обработать его закрытие."""
    pygame.init()
    try:
        screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption("Бесконечная ферма")
        clock = pygame.time.Clock()
        font = pygame.font.SysFont("arial", 26)
        well_sprite = load_sprite("well.png", height=72)
        well_rect = well_sprite.get_rect(midbottom=(840, 100))
        refill_label = font.render(
            f"Пополнить: {WATER_PRICE}",
            True,
            (255, 255, 255),
        )
        grass_sprite = load_sprite("grass.png", height=26)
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
            screen.fill(BACKGROUND_COLOR)
            pygame.draw.rect(screen, (165, 111, 72), game.pasture.bounds)
            for patch in game.pasture.grass:
                if patch.is_alive:
                    grass_rect = grass_sprite.get_rect(center=patch.position)
                    screen.blit(grass_sprite, grass_rect)

            well = game.pasture.well
            status = (
                f"{game.player}   Монеты: {game.economy.balance}   "
                f"Вода: {well.water}/{well.capacity}"
            )
            screen.blit(font.render(status, True, (255, 255, 255)), (20, 20))

            screen.blit(well_sprite, well_rect)
            screen.blit(
                refill_label,
                refill_label.get_rect(
                    midright=(well_rect.left - 10, well_rect.centery)
                ),
            )

            pygame.display.flip()
    finally:
        pygame.quit()