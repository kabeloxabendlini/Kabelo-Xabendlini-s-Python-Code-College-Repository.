import asyncio
import pygame
from pygame.sprite import Group

from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from sounds import SoundManager
import game_functions as gf

async def run_game():
    pygame.init()
    ai_settings = Settings()

    info = pygame.display.Info()
    ai_settings.screen_width = info.current_w
    ai_settings.screen_height = info.current_h

    screen = pygame.display.set_mode(
        (ai_settings.screen_width, ai_settings.screen_height)
    )
    pygame.display.set_caption("Alien Invasion")

    sounds = SoundManager()
    play_button = Button(ai_settings, screen, "PLAY")
    stats = GameStats(ai_settings)
    sb = Scoreboard(ai_settings, screen, stats)

    ship = Ship(ai_settings, screen)
    bullets = Group()
    alien_bullets = Group()
    powerups = Group()
    aliens = Group()

    stars = gf.create_stars(ai_settings)
    gf.create_fleet(ai_settings, screen, ship, aliens)

    clock = pygame.time.Clock()

    while True:
        gf.check_events(
            ai_settings, screen, stats, sb, play_button,
            ship, aliens, bullets, alien_bullets, powerups, sounds
        )

        if stats.game_active and not stats.game_paused:
            if stats.ship_hit_timer > 0:
                stats.ship_hit_timer -= 1
            else:
                ship.update()
                gf.update_bullets(
                    ai_settings, screen, stats, sb,
                    ship, aliens, bullets, powerups, sounds
                )
                gf.update_alien_bullets(
                    ai_settings, screen, stats, sb,
                    ship, aliens, bullets, alien_bullets, powerups, sounds
                )
                gf.update_powerups(
                    ai_settings, stats, sb, ship, powerups, sounds
                )
                gf.update_aliens(
                    ai_settings, screen, stats, sb,
                    ship, aliens, bullets, alien_bullets, powerups, sounds
                )

        gf.update_screen(
            ai_settings, screen, stats, sb, ship, aliens,
            bullets, alien_bullets, powerups, play_button, stars
        )

        clock.tick(60)
        await asyncio.sleep(0)

asyncio.run(run_game())
