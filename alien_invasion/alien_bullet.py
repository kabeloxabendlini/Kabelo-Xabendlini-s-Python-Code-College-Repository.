import pygame
from pygame.sprite import Sprite

class AlienBullet(Sprite):
    """Red plasma bolt fired downward by aliens."""

    def __init__(self, ai_settings, screen, alien):
        super().__init__()
        self.screen = screen
        self.rect = pygame.Rect(0, 0, 5, 16)
        self.rect.centerx = alien.rect.centerx
        self.rect.top = alien.rect.bottom
        self.y = float(self.rect.y)
        self.speed = 3.2 + (ai_settings.alien_speed_factor * 1.4)

    def update(self):
        self.y += self.speed
        self.rect.y = int(self.y)

    def draw_bullet(self):
        glow = self.rect.inflate(4, 4)
        pygame.draw.rect(self.screen, (140, 0, 40), glow, border_radius=3)
        pygame.draw.rect(self.screen, (255, 70, 110), self.rect, border_radius=2)
