"""Интерфейс игры «Бесконечная ферма»."""

import pygame

WINDOW_SIZE = (960, 600)
BACKGROUND_COLOR = (100, 158, 85)
FPS = 60


def run() -> None:
    """Открыть игровое окно и обработать его закрытие."""
    pygame.init()
    try:
        screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption("Бесконечная ферма")
        clock = pygame.time.Clock()

        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            screen.fill(BACKGROUND_COLOR)
            pygame.display.flip()
            clock.tick(FPS)
    finally:
        pygame.quit()