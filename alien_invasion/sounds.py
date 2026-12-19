import pygame

class SoundManager:
    def __init__(self):
        self.enabled = False
        self._initialized = False

    def _ensure_init(self):
        if self._initialized:
            return
        self._initialized = True
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.laser = pygame.mixer.Sound("sounds/laser.wav")
            self.alien_laser = pygame.mixer.Sound("sounds/alien_laser.wav")
            self.explosion = pygame.mixer.Sound("sounds/explosion.wav")
            self.powerup = pygame.mixer.Sound("sounds/powerup.wav")
            self.ship_hit = pygame.mixer.Sound("sounds/ship_hit.wav")
            self.enabled = True
        except Exception:
            self.enabled = False

    def play(self, name):
        self._ensure_init()
        if self.enabled and hasattr(self, name):
            try:
                getattr(self, name).play()
            except Exception:
                pass