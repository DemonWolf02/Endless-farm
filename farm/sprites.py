"""Загрузка спрайтов «Бесконечной фермы»."""

from pathlib import Path

import pygame

SPRITES_DIR = Path(__file__).resolve().parents[1] / "assets" / "sprites"


def load_sprite(filename: str, height: int) -> pygame.Surface:
    """Загрузить PNG и изменить высоту с сохранением пропорций."""
    sprite = pygame.image.load(str(SPRITES_DIR / filename)).convert_alpha()
    width = max(1, round(sprite.get_width() * height / sprite.get_height()))
    return pygame.transform.scale(sprite, (width, height))