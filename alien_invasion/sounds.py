import array
import math
import random
import pygame

class SoundManager:
    """Generates retro 8-bit sound effects safely on both desktop and Pygbag web."""

    def __init__(self):
        self.enabled = False
        self._initialized = False

    def _ensure_init(self):
        if self._initialized:
            return
        self._initialized = True
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.laser = self._make_sweep(920, 240, 0.11, volume=0.22, wave="square")
            self.alien_laser = self._make_sweep(420, 140, 0.14, volume=0.16, wave="saw")
            self.explosion = self._make_noise(0.22, volume=0.28)
            self.powerup = self._make_sweep(380, 980, 0.22, volume=0.25, wave="square")
            self.ship_hit = self._make_sweep(220, 55, 0.40, volume=0.35, wave="saw")
            self.enabled = True
        except Exception:
            self.enabled = False

    def _make_sweep(self, f_start, f_end, duration, volume=0.25, wave="square"):
        rate = 22050
        n_samples = int(rate * duration)
        buf = array.array("h")
        phase = 0.0
        for i in range(n_samples):
            t = i / n_samples
            freq = f_start + (f_end - f_start) * t
            phase += (2.0 * math.pi * freq) / rate
            raw = 1.0 if math.sin(phase) >= 0 else -1.0
            if wave == "saw":
                raw = 2.0 * ((phase / (2.0 * math.pi)) % 1.0) - 1.0
            env = 1.0 - t
            buf.append(int(raw * env * volume * 32767))
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _make_noise(self, duration, volume=0.25):
        rate = 22050
        n_samples = int(rate * duration)
        buf = array.array("h")
        val = 0.0
        for i in range(n_samples):
            t = i / n_samples
            if i % 6 == 0:
                val = random.uniform(-1.0, 1.0)
            env = (1.0 - t) ** 1.5
            buf.append(int(val * env * volume * 32767))
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def play(self, name):
        self._ensure_init()
        if self.enabled and hasattr(self, name):
            try:
                getattr(self, name).play()
            except Exception:
                pass
