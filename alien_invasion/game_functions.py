import sys
import random
import math
import pygame
from bullet import Bullet
from alien import Alien
from alien_bullet import AlienBullet
from powerup import PowerUp

touch_left_rect = None
touch_right_rect = None
touch_shoot_rect = None

_FONTS = {}
_PANEL_SURF = None
_PANEL_WIDTH = None

def _exit_app(stats):
    if sys.platform != "emscripten":
        pygame.quit()
        sys.exit()
    stats.show_quit_confirm = False
    stats.game_active = False
    stats.show_game_over = False
    stats.game_paused = False
    pygame.mouse.set_visible(True)

def _get_font(size, bold=False):
    key = (size, bold)
    if key not in _FONTS:
        _FONTS[key] = pygame.font.SysFont("consolas", size, bold=bold)
    return _FONTS[key]

def _get_panel_surface(width, height):
    global _PANEL_SURF, _PANEL_WIDTH
    if _PANEL_SURF is None or _PANEL_WIDTH != width:
        _PANEL_WIDTH = width
        _PANEL_SURF = pygame.Surface((width, height), pygame.SRCALPHA)
        for i in range(height):
            alpha = int(200 - (i / height) * 80)
            pygame.draw.line(_PANEL_SURF, (0, 0, 50, alpha), (0, i), (width, i))
        pygame.draw.line(_PANEL_SURF, (0, 255, 255), (0, 0), (width, 0), 1)
        pygame.draw.line(_PANEL_SURF, (0, 80, 120), (0, 1), (width, 1), 1)
    return _PANEL_SURF

def create_stars(ai_settings):
    stars = []
    for _ in range(ai_settings.star_count):
        x = random.randint(0, ai_settings.screen_width)
        y = random.randint(0, ai_settings.screen_height)
        size = random.randint(1, 3)
        brightness = random.randint(150, 255)
        stars.append((x, y, size, brightness))
    return stars

def draw_stars(screen, stars):
    for (x, y, size, brightness) in stars:
        pygame.draw.circle(screen, (brightness, brightness, brightness), (x, y), size)

def draw_explosions(screen, stats):
    still_exploding = []
    for (cx, cy, timer) in stats.flash_aliens:
        if timer > 0:
            progress = 1 - (timer / 12)
            radius = int(5 + 40 * progress)
            alpha = int(255 * (timer / 12))
            ring1 = pygame.Surface((radius * 2 + 4, radius * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(ring1, (255, 140, 0, alpha), (radius + 2, radius + 2), radius, 3)
            screen.blit(ring1, (cx - radius - 2, cy - radius - 2))
            inner_r = max(1, radius - 10)
            ring2 = pygame.Surface((inner_r * 2 + 4, inner_r * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(ring2, (255, 255, 0, alpha), (inner_r + 2, inner_r + 2), inner_r, 2)
            screen.blit(ring2, (cx - inner_r - 2, cy - inner_r - 2))
            core_r = max(1, radius - 20)
            core = pygame.Surface((core_r * 2, core_r * 2), pygame.SRCALPHA)
            pygame.draw.circle(core, (255, 255, 255, min(255, alpha + 80)), (core_r, core_r), core_r)
            screen.blit(core, (cx - core_r, cy - core_r))
            still_exploding.append((cx, cy, timer - 1))
    stats.flash_aliens = still_exploding
def draw_level_up_banner(screen, ai_settings, stats):
    if stats.show_level_up:
        overlay = pygame.Surface((ai_settings.screen_width, ai_settings.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 60))
        screen.blit(overlay, (0, 0))
        cx, cy = ai_settings.screen_width // 2, ai_settings.screen_height // 2
        title = _get_font(80, True).render(f"LEVEL {stats.level}", True, (0, 255, 255))
        screen.blit(title, title.get_rect(center=(cx, cy - 30)))
        sub = _get_font(32).render("Aliens are faster!", True, (200, 200, 100))
        screen.blit(sub, sub.get_rect(center=(cx, cy + 50)))
        stats.level_up_timer -= 1
        if stats.level_up_timer <= 0:
            stats.show_level_up = False

def draw_lives_lost(screen, ai_settings, stats):
    if stats.show_lives_lost:
        alpha = min(200, stats.lives_lost_timer * 10)
        overlay = pygame.Surface((ai_settings.screen_width, ai_settings.screen_height), pygame.SRCALPHA)
        overlay.fill((150, 0, 0, alpha))
        screen.blit(overlay, (0, 0))
        cx, cy = ai_settings.screen_width // 2, ai_settings.screen_height // 2
        msg = _get_font(60, True).render("SHIP DESTROYED!", True, (255, 80, 80))
        screen.blit(msg, msg.get_rect(center=(cx, cy)))
        lives_msg = _get_font(30).render(f"{stats.ships_left} ship(s) remaining", True, (255, 180, 180))
        screen.blit(lives_msg, lives_msg.get_rect(center=(cx, cy + 60)))
        stats.lives_lost_timer -= 1
        if stats.lives_lost_timer <= 0:
            stats.show_lives_lost = False

def draw_game_over(screen, ai_settings, stats):
    cx, cy = ai_settings.screen_width // 2, ai_settings.screen_height // 2
    title = _get_font(80, True).render("GAME OVER", True, (255, 60, 60))
    screen.blit(title, title.get_rect(center=(cx, cy - 160)))
    pygame.draw.line(screen, (255, 60, 60), (cx - 200, cy - 110), (cx + 200, cy - 110), 2)
    font_score = _get_font(40, True)
    screen.blit(font_score.render(f"Score: {stats.score:,}", True, (0, 255, 255)), font_score.render(f"Score: {stats.score:,}", True, (0, 255, 255)).get_rect(center=(cx, cy - 70)))
    screen.blit(font_score.render(f"Best:  {stats.high_score:,}", True, (100, 180, 255)), font_score.render(f"Best:  {stats.high_score:,}", True, (100, 180, 255)).get_rect(center=(cx, cy - 15)))
    screen.blit(font_score.render(f"Level: {stats.level}", True, (200, 200, 100)), font_score.render(f"Level: {stats.level}", True, (200, 200, 100)).get_rect(center=(cx, cy + 40)))
    pygame.draw.line(screen, (0, 100, 160), (cx - 200, cy + 80), (cx + 200, cy + 80), 1)

def draw_quit_confirm(screen, ai_settings):
    overlay = pygame.Surface((ai_settings.screen_width, ai_settings.screen_height), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))
    cx, cy = ai_settings.screen_width // 2, ai_settings.screen_height // 2
    msg = _get_font(52, True).render("Quit the game?", True, (0, 255, 255))
    screen.blit(msg, msg.get_rect(center=(cx, cy - 40)))
    hint = _get_font(28).render("Y = Title   |   N = Cancel   |   ESC = Exit", True, (200, 200, 200))
    screen.blit(hint, hint.get_rect(center=(cx, cy + 30)))

def draw_controls(screen, ai_settings):
    global touch_left_rect, touch_right_rect, touch_shoot_rect
    panel_height = 60
    panel_y = ai_settings.screen_height - panel_height
    screen.blit(_get_panel_surface(ai_settings.screen_width, panel_height), (0, panel_y))
    btn_w, btn_h, margin, gap = 70, 44, 12, 6
    btn_y = panel_y + (panel_height - btn_h) // 2
    touch_left_rect = pygame.Rect(margin, btn_y, btn_w, btn_h)
    touch_right_rect = pygame.Rect(margin + btn_w + gap, btn_y, btn_w, btn_h)
    touch_shoot_rect = pygame.Rect(ai_settings.screen_width - btn_w - margin, btn_y, btn_w, btn_h)
    for rect, col, sym, lbl in [
        (touch_left_rect, (0, 200, 255), "<", "LEFT"),
        (touch_right_rect, (0, 200, 255), ">", "RIGHT"),
        (touch_shoot_rect, (255, 80, 80), "^", "FIRE"),
    ]:
        pygame.draw.rect(screen, (*col, 180), rect, 2, border_radius=10)
        s_surf = _get_font(22, True).render(sym, True, col)
        screen.blit(s_surf, s_surf.get_rect(center=(rect.centerx, rect.centery - 5)))
        l_surf = _get_font(11, True).render(lbl, True, col)
        screen.blit(l_surf, l_surf.get_rect(center=(rect.centerx, rect.bottom - 8)))
    font = _get_font(13, True)
    hints = ["[< >] Move", "[SPC] Shoot", "[P] Pause", "[Q] Quit"]
    c_start = margin + btn_w * 2 + gap + 20
    c_width = (ai_settings.screen_width - btn_w - margin - 20) - c_start
    for i, hint in enumerate(hints):
        x = int(c_start + (i + 0.5) * c_width / len(hints))
        h_surf = font.render(hint, True, (0, 180, 220))
        screen.blit(h_surf, h_surf.get_rect(center=(x, panel_y + panel_height // 2)))
def check_keydown_events(event, ai_settings, screen, stats, ship, bullets, sounds):
    if event.key == pygame.K_F11:
        pygame.display.toggle_fullscreen()
        return

    if stats.show_quit_confirm:
        if event.key == pygame.K_y:
            stats.show_quit_confirm = False
            stats.game_active = False
            stats.show_game_over = False
            stats.game_paused = False
            pygame.mouse.set_visible(True)
        elif event.key == pygame.K_n:
            stats.show_quit_confirm = False
            stats.game_paused = False
        elif event.key == pygame.K_ESCAPE:
            _exit_app(stats)
        return

    if event.key == pygame.K_ESCAPE and not stats.game_active:
        _exit_app(stats)

    if event.key == pygame.K_RIGHT:
        ship.moving_right = True
    elif event.key == pygame.K_LEFT:
        ship.moving_left = True
    elif event.key == pygame.K_SPACE:
        if stats.game_active and not stats.game_paused:
            fire_bullet(ai_settings, screen, ship, bullets, sounds)
    elif event.key == pygame.K_p:
        if stats.game_active:
            stats.game_paused = not stats.game_paused
    elif event.key == pygame.K_q:
        if stats.game_active:
            stats.show_quit_confirm = True
            stats.game_paused = True

def check_keyup_events(event, ship):
    if event.key == pygame.K_RIGHT:
        ship.moving_right = False
    elif event.key == pygame.K_LEFT:
        ship.moving_left = False

def check_touch_events(event, ai_settings, screen, stats, ship, bullets, sounds):
    global touch_left_rect, touch_right_rect, touch_shoot_rect
    if touch_left_rect is None:
        return
    pos = event.pos
    if event.type in (pygame.MOUSEBUTTONDOWN, pygame.FINGERDOWN):
        if touch_left_rect.collidepoint(pos):
            ship.moving_left = True
        if touch_right_rect.collidepoint(pos):
            ship.moving_right = True
        if touch_shoot_rect.collidepoint(pos):
            if not stats.game_paused:
                fire_bullet(ai_settings, screen, ship, bullets, sounds)
    elif event.type in (pygame.MOUSEBUTTONUP, pygame.FINGERUP):
        if touch_left_rect.collidepoint(pos):
            ship.moving_left = False
        if touch_right_rect.collidepoint(pos):
            ship.moving_right = False

def check_events(ai_settings, screen, stats, sb, play_button, ship, aliens, bullets, alien_bullets, powerups, sounds):
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            if stats.game_active:
                stats.show_quit_confirm = True
                stats.game_paused = True
            else:
                _exit_app(stats)
        elif event.type == pygame.KEYDOWN:
            check_keydown_events(event, ai_settings, screen, stats, ship, bullets, sounds)
        elif event.type == pygame.KEYUP:
            check_keyup_events(event, ship)
        elif event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            if stats.game_active:
                check_touch_events(event, ai_settings, screen, stats, ship, bullets, sounds)
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                check_play_button(ai_settings, screen, stats, sb, play_button,
                                  ship, aliens, bullets, alien_bullets, powerups, sounds, mouse_x, mouse_y)
        elif event.type in (pygame.FINGERDOWN, pygame.FINGERUP):
            if stats.game_active:
                event.pos = (int(event.x * ai_settings.screen_width),
                             int(event.y * ai_settings.screen_height))
                check_touch_events(event, ai_settings, screen, stats, ship, bullets, sounds)
def check_play_button(ai_settings, screen, stats, sb, play_button,
                      ship, aliens, bullets, alien_bullets, powerups, sounds, mouse_x, mouse_y):
    if play_button.rect.collidepoint(mouse_x, mouse_y) and not stats.game_active:
        ai_settings.initialize_dynamic_settings()
        pygame.mouse.set_visible(False)
        stats.reset_stats()
        stats.game_active = True
        stats.game_paused = False
        stats.show_game_over = False
        stats.show_level_up = False
        stats.show_lives_lost = False
        stats.show_quit_confirm = False
        stats.ship_hit_timer = 0
        stats.flash_aliens = []
        ship.shield_active = False
        ship.rapid_timer = 0
        sb.prep_score()
        sb.prep_high_score()
        sb.prep_level()
        sb.prep_ships()
        aliens.empty()
        bullets.empty()
        alien_bullets.empty()
        powerups.empty()
        create_fleet(ai_settings, screen, ship, aliens)
        ship.center_ship()
        sounds.play("powerup")

def fire_bullet(ai_settings, screen, ship, bullets, sounds):
    max_bullets = ai_settings.bullets_allowed * (2 if getattr(ship, "rapid_timer", 0) > 0 else 1)
    if len(bullets) < max_bullets:
        bullets.add(Bullet(ai_settings, screen, ship))
        sounds.play("laser")

def update_screen(ai_settings, screen, stats, sb, ship, aliens, bullets, alien_bullets, powerups, play_button, stars):
    screen.fill(ai_settings.bg_color)
    draw_stars(screen, stars)
    for bullet in bullets.sprites():
        bullet.draw_bullet()
    for abullet in alien_bullets.sprites():
        abullet.draw_bullet()
    for p in powerups.sprites():
        p.draw()
    ship.blitme()
    if getattr(ship, "shield_active", False):
        pygame.draw.circle(screen, (80, 190, 255), ship.rect.center, max(ship.rect.width, ship.rect.height) // 2 + 8, 2)
    aliens.draw(screen)
    draw_explosions(screen, stats)
    sb.show_score()
    draw_controls(screen, ai_settings)

    cx, cy = ai_settings.screen_width // 2, ai_settings.screen_height // 2
    if not stats.game_active:
        overlay = pygame.Surface((ai_settings.screen_width, ai_settings.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 20, 190))
        screen.blit(overlay, (0, 0))
        if stats.show_game_over:
            draw_game_over(screen, ai_settings, stats)
            play_button.set_center_y(cy + 145)
        else:
            title = _get_font(72, True).render("ALIEN INVASION", True, (0, 255, 255))
            screen.blit(title, title.get_rect(center=(cx, cy - 80)))
            hint = _get_font(20).render("Press F11 for fullscreen  |  ESC to exit", True, (80, 120, 160))
            screen.blit(hint, hint.get_rect(center=(cx, cy + 75)))
            play_button.set_center_y(cy)
        play_button.draw_button()
    if stats.show_level_up:
        draw_level_up_banner(screen, ai_settings, stats)
    if stats.show_lives_lost:
        draw_lives_lost(screen, ai_settings, stats)
    if stats.game_paused and stats.game_active and not stats.show_quit_confirm:
        overlay = pygame.Surface((ai_settings.screen_width, ai_settings.screen_height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))
        pause_text = _get_font(72, True).render("PAUSED", True, (0, 255, 255))
        screen.blit(pause_text, pause_text.get_rect(center=(cx, cy - 30)))
        hint_text = _get_font(28).render("Press P to resume", True, (200, 200, 200))
        screen.blit(hint_text, hint_text.get_rect(center=(cx, cy + 40)))
    if stats.show_quit_confirm:
        draw_quit_confirm(screen, ai_settings)
    pygame.display.flip()
def update_bullets(ai_settings, screen, stats, sb, ship, aliens, bullets, powerups, sounds):
    bullets.update()
    if getattr(ship, "rapid_timer", 0) > 0:
        ship.rapid_timer -= 1
    for bullet in bullets.copy():
        if bullet.rect.bottom <= 0:
            bullets.remove(bullet)
    collisions = pygame.sprite.groupcollide(bullets, aliens, True, True)
    if collisions:
        sounds.play("explosion")
        for aliens_hit in collisions.values():
            stats.score += ai_settings.alien_points * len(aliens_hit)
            sb.prep_score()
            for alien in aliens_hit:
                stats.flash_aliens.append((alien.rect.centerx, alien.rect.centery, 12))
                if random.random() < 0.15:
                    powerups.add(PowerUp(screen, alien.rect.center))
        if stats.score > stats.high_score:
            stats.high_score = stats.score
            stats.save_high_score()
            sb.prep_high_score()
    if len(aliens) == 0:
        bullets.empty()
        ai_settings.increase_speed()
        stats.level += 1
        sb.prep_level()
        stats.show_level_up = True
        stats.level_up_timer = 120
        sounds.play("powerup")
        create_fleet(ai_settings, screen, ship, aliens)

def update_alien_bullets(ai_settings, screen, stats, sb, ship, aliens, bullets, alien_bullets, powerups, sounds):
    alien_bullets.update()
    bottom_limit = screen.get_rect().bottom - 60
    for ab in alien_bullets.copy():
        if ab.rect.top >= bottom_limit:
            alien_bullets.remove(ab)
    if pygame.sprite.spritecollideany(ship, alien_bullets):
        alien_bullets.empty()
        if getattr(ship, "shield_active", False):
            ship.shield_active = False
            sounds.play("explosion")
        else:
            ship_hit(ai_settings, screen, stats, sb, ship, aliens, bullets, alien_bullets, powerups, sounds)

def update_powerups(ai_settings, stats, sb, ship, powerups, sounds):
    powerups.update()
    for p in powerups.copy():
        if p.rect.top >= ai_settings.screen_height - 60:
            powerups.remove(p)
        elif p.rect.colliderect(ship.rect):
            sounds.play("powerup")
            if p.kind == "RAPID":
                ship.rapid_timer = 480
            elif p.kind == "SHIELD":
                ship.shield_active = True
            elif p.kind == "LIFE" and stats.ships_left < 5:
                stats.ships_left += 1
                sb.prep_ships()
            powerups.remove(p)

def ship_hit(ai_settings, screen, stats, sb, ship, aliens, bullets, alien_bullets, powerups, sounds):
    sounds.play("ship_hit")
    ship.shield_active = False
    ship.rapid_timer = 0
    stats.ships_left -= 1
    sb.prep_ships()
    if stats.ships_left > 0:
        stats.show_lives_lost = True
        stats.lives_lost_timer = 80
        stats.ship_hit_timer = 30
    else:
        stats.game_active = False
        stats.show_game_over = True
        pygame.mouse.set_visible(True)
    aliens.empty()
    bullets.empty()
    alien_bullets.empty()
    powerups.empty()
    create_fleet(ai_settings, screen, ship, aliens)
    ship.center_ship()

def update_aliens(ai_settings, screen, stats, sb, ship, aliens, bullets, alien_bullets, powerups, sounds):
    for alien in aliens.sprites():
        if alien.check_edges():
            for a in aliens.sprites():
                a.rect.y += ai_settings.fleet_drop_speed
            ai_settings.fleet_direction *= -1
            break
    aliens.update()
    fire_chance = min(0.03, 0.008 + stats.level * 0.002)
    if aliens and len(alien_bullets) < (2 + stats.level) and random.random() < fire_chance:
        shooter = random.choice(aliens.sprites())
        alien_bullets.add(AlienBullet(ai_settings, screen, shooter))
        sounds.play("alien_laser")
    bottom_limit = screen.get_rect().bottom - 60
    if pygame.sprite.spritecollideany(ship, aliens) or any(a.rect.bottom >= bottom_limit for a in aliens.sprites()):
        ship_hit(ai_settings, screen, stats, sb, ship, aliens, bullets, alien_bullets, powerups, sounds)

def create_fleet(ai_settings, screen, ship, aliens):
    sample = Alien(ai_settings, screen)
    cols = int((ai_settings.screen_width - 2 * sample.rect.width) / (2 * sample.rect.width))
    rows = int((ai_settings.screen_height - 85 - 3 * sample.rect.height - ship.rect.height) / (2 * sample.rect.height))
    for r in range(rows):
        for c in range(cols):
            alien = Alien(ai_settings, screen)
            alien.x = alien.rect.width + 2 * alien.rect.width * c
            alien.rect.x = alien.x
            alien.rect.y = 85 + alien.rect.height * r + 5 * r
            aliens.add(alien)
