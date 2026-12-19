import json
from pathlib import Path

class GameStats:
    """Track statistics for Alien Invasion."""

    def __init__(self, ai_settings):
        self.ai_settings = ai_settings
        self.high_score_file = Path("highscore.json")
        self.high_score = self._load_high_score()

        self.reset_stats()
        self.game_active = False
        self.game_paused = False

        self.flash_aliens = []
        self.show_level_up = False
        self.level_up_timer = 0
        self.show_lives_lost = False
        self.lives_lost_timer = 0
        self.ship_hit_timer = 0
        self.show_game_over = False
        self.show_quit_confirm = False

    def reset_stats(self):
        self.ships_left = self.ai_settings.ship_limit
        self.score = 0
        self.level = 1

    def _load_high_score(self):
        try:
            if self.high_score_file.exists():
                data = json.loads(self.high_score_file.read_text(encoding="utf-8"))
                return int(data.get("high_score", 0))
        except Exception:
            pass
        return 0

    def save_high_score(self):
        try:
            self.high_score_file.write_text(
                json.dumps({"high_score": self.high_score}), encoding="utf-8"
            )
        except Exception:
            pass
