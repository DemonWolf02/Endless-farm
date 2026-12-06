"""Интерфейс игры «Бесконечная ферма»."""

import pygame
from farm.game import FarmGame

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

        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            screen.fill(BACKGROUND_COLOR)
            pygame.draw.rect(screen, (165, 111, 72), game.pasture.bounds)

            well = game.pasture.well
            status = (
                f"{game.player}   Монеты: {game.economy.balance}   "
                f"Вода: {well.water}/{well.capacity}"
            )
            screen.blit(font.render(status, True, (255, 255, 255)), (20, 20))
            pygame.display.flip()
            clock.tick(FPS)
    finally:
        pygame.quit()