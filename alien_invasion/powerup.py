import math
import random
import pygame
from pygame.sprite import Sprite

POWERUP_STYLES = {
    "RAPID":  ((0, 255, 180), "R"),
    "SHIELD": ((80, 170, 255), "S"),
    "LIFE":   ((255, 210, 60), "+"),
}

class PowerUp(Sprite):
    """Falling upgrade capsule dropped by defeated aliens."""

    def __init__(self, screen, center_pos):
        super().__init__()
        self.screen = screen
        self.kind = random.choice(["RAPID", "SHIELD", "LIFE"])
        self.color, self.letter = POWERUP_STYLES[self.kind]
        self.rect = pygame.Rect(0, 0, 26, 26)
        self.rect.center = center_pos
        self.y = float(self.rect.y)
        self.speed = 2.2
        self.pulse = 0.0
        self.font = pygame.font.SysFont("consolas", 16, bold=True)
        self.glyph = self.font.render(self.letter, True, (10, 15, 30))

    def update(self):
        self.y += self.speed
        self.rect.y = int(self.y)
        self.pulse = (self.pulse + 0.12) % (2 * math.pi)

    def draw(self):
        r = 13 + int(2 * math.sin(self.pulse))
        pygame.draw.circle(self.screen, self.color, self.rect.center, r)
        pygame.draw.circle(self.screen, (255, 255, 255), self.rect.center, r, 2)
        self.screen.blit(self.glyph, self.glyph.get_rect(center=self.rect.center))
