"""Интерфейс игры «Бесконечная ферма»."""

import pygame

from farm.game import FarmGame
from farm.economy import WATER_PRICE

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
        refill_button = pygame.Rect(20, 545, 260, 40)
        refill_label = font.render(
            f"Пополнить: {WATER_PRICE}",
            True,
            (255, 255, 255),
        )

        running = True
        while running:
            dt = clock.tick(FPS) / 1000.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if refill_button.collidepoint(event.pos):
                        game.refill_well()
                    else:
                        game.water_at(event.pos)

            game.update(dt)
            screen.fill(BACKGROUND_COLOR)
            pygame.draw.rect(screen, (165, 111, 72), game.pasture.bounds)
            for patch in game.pasture.grass:
                if patch.is_alive:
                    pygame.draw.circle(screen, (55, 134, 55), patch.position, 10)

            well = game.pasture.well
            status = (
                f"{game.player}   Монеты: {game.economy.balance}   "
                f"Вода: {well.water}/{well.capacity}"
            )
            screen.blit(font.render(status, True, (255, 255, 255)), (20, 20))

            pygame.draw.rect(screen, (48, 96, 142), refill_button)
            screen.blit(
                refill_label,
                refill_label.get_rect(center=refill_button.center),
            )

            pygame.display.flip()
            clock.tick(FPS)
    finally:
        pygame.quit()