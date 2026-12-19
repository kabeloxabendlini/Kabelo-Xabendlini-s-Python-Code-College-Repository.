import pygame
import pygame.font

class Scoreboard:
    """A class to report scoring information."""

    def __init__(self, ai_settings, screen, stats):
        self.screen = screen
        self.screen_rect = screen.get_rect()
        self.ai_settings = ai_settings
        self.stats = stats

        self.text_color = (0, 255, 255)
        self.label_color = (100, 180, 255)
        self.divider_color = (0, 100, 160)
        self.font = pygame.font.SysFont("consolas", 34, bold=True)
        self.label_font = pygame.font.SysFont("consolas", 14)
        self.hud_height = 80

        self._build_static_hud()

        self.prep_score()
        self.prep_high_score()
        self.prep_level()
        self.prep_ships()

    def _build_static_hud(self):
        w = self.screen_rect.width
        self.hud_surf = pygame.Surface((w, self.hud_height), pygame.SRCALPHA)

        for i in range(self.hud_height):
            alpha = int(220 - (i / self.hud_height) * 180)
            pygame.draw.line(self.hud_surf, (0, 0, 40, alpha), (0, i), (w, i))

        pygame.draw.line(
            self.hud_surf, (0, 180, 255), (0, self.hud_height - 2), (w, self.hud_height - 2), 1
        )
        pygame.draw.line(
            self.hud_surf, (0, 80, 120), (0, self.hud_height - 1), (w, self.hud_height - 1), 1
        )

        quarter = w // 4
        for x in (quarter, quarter * 2, quarter * 3):
            pygame.draw.line(
                self.hud_surf, self.divider_color, (x, 10), (x, self.hud_height - 10), 1
            )

        self.section_centers = (
            quarter // 2,
            quarter + quarter // 2,
            quarter * 2 + quarter // 2,
            quarter * 3 + quarter // 2,
        )

        labels = ("LEVEL", "BEST", "SCORE", "LIVES")
        for label, cx in zip(labels, self.section_centers):
            lbl = self.label_font.render(label, True, self.label_color)
            lbl_rect = lbl.get_rect(centerx=cx, top=8)
            underline_y = lbl_rect.bottom + 2
            pygame.draw.line(
                self.hud_surf,
                self.divider_color,
                (lbl_rect.left, underline_y),
                (lbl_rect.right, underline_y),
                1,
            )
            self.hud_surf.blit(lbl, lbl_rect)

    def prep_score(self):
        rounded_score = int(round(self.stats.score, -1))
        score_str = f"{rounded_score:,}"
        self.score_image = self.font.render(score_str, True, self.text_color)
        self.score_rect = self.score_image.get_rect(
            centerx=self.section_centers[2], top=38
        )

    def prep_high_score(self):
        high_score = int(round(self.stats.high_score, -1))
        high_score_str = f"{high_score:,}"
        self.high_score_image = self.font.render(high_score_str, True, self.text_color)
        self.high_score_rect = self.high_score_image.get_rect(
            centerx=self.section_centers[1], top=38
        )

    def prep_level(self):
        self.level_image = self.font.render(str(self.stats.level), True, self.text_color)
        self.level_rect = self.level_image.get_rect(
            centerx=self.section_centers[0], top=38
        )

    def prep_ships(self):
        pass

    def show_score(self):
        self.screen.blit(self.hud_surf, (0, 0))
        self.screen.blit(self.level_image, self.level_rect)
        self.screen.blit(self.high_score_image, self.high_score_rect)
        self.screen.blit(self.score_image, self.score_rect)

        ships_cx = self.section_centers[3]
        if self.stats.ships_left > 0:
            icon_w = 24
            total_w = icon_w * self.stats.ships_left
            start_x = ships_cx - total_w // 2
            top_y = 40
            for i in range(self.stats.ships_left):
                cx = start_x + i * icon_w + icon_w // 2
                points = [(cx, top_y), (cx - 8, top_y + 18), (cx + 8, top_y + 18)]
                pygame.draw.polygon(self.screen, (0, 255, 255), points)
        else:
            over = self.label_font.render("GAME OVER", True, (255, 60, 60))
            self.screen.blit(over, over.get_rect(centerx=ships_cx, top=42))
