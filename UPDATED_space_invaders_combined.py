from pathlib import Path
import random
import pygame

# Window and timing settings.
WIDTH = 800
HEIGHT = 600
FPS = 60
STAR_COUNT = 90

# Player and bullet settings. Speeds are pixels per second.
PLAYER_SPEED = 300
PLAYER_BULLET_SPEED = 420
INVADER_BULLET_SPEED = 220
PLAYER_SHOT_INTERVAL = 0.18
INVADER_SHOT_INTERVAL = 0.8
RESPAWN_INVULNERABILITY = 0.75

# Invader formation settings.
INVADER_DROP = 18
FLEET_MARGIN = 10

# Colours.
BG = (10, 12, 24)
WHITE = (240, 240, 255)
GREEN = (80, 220, 140)
DARK_GREEN = (18, 100, 62)
MINT = (180, 255, 205)
YELLOW = (255, 230, 80)
RED = (240, 90, 90)

ASSET_FOLDER = Path(__file__).parent

def load_alien_image(filename, fallback_colour):
    """Load an alien image, or create a coloured fallback if it is absent."""
    try:
        image = pygame.image.load(ASSET_FOLDER / filename).convert_alpha()
        return pygame.transform.smoothscale(image, (40, 30))
    except (pygame.error, FileNotFoundError):
        image = pygame.Surface((40, 30), pygame.SRCALPHA)
        pygame.draw.rect(image, fallback_colour, image.get_rect(), border_radius=6)
        pygame.draw.circle(image, BG, (13, 12), 3)
        pygame.draw.circle(image, BG, (27, 12), 3)
        return image


def load_defender_image():
    """Load the player sprite, with a simple fallback if the PNG is absent."""
    try:
        image = pygame.image.load(ASSET_FOLDER / "defender1.png").convert_alpha()
        # Use normal scaling so the pixel-art edges remain crisp.
        return pygame.transform.scale(image, (42, 32))
    except (pygame.error, FileNotFoundError):
        image = pygame.Surface((42, 32), pygame.SRCALPHA)
        pygame.draw.polygon(
            image,
            GREEN,
            [(2, 30), (8, 20), (16, 20), (20, 5), (24, 20), (34, 20), (40, 30)],
        )
        return image


def load_audio():
    """Load optional background music and shooting audio without breaking the game."""
    try:
        pygame.mixer.init()
    except pygame.error:
        return None

    shoot_sound = ASSET_FOLDER / "lasergun.mp3"
    music_path = ASSET_FOLDER / "sound.mp3"

    try:
        if shoot_sound.exists():
            shoot_sound = pygame.mixer.Sound(shoot_sound)
            shoot_sound.set_volume(0.35)

        if music_path.exists():
            pygame.mixer.music.load(music_path)
            pygame.mixer.music.set_volume(0.20)
            pygame.mixer.music.play(-1)  # Repeat background music forever.
    except pygame.error:
        # Missing or unsupported audio must not prevent the game from opening.
        return None

    return shoot_sound


def create_starfield():
    # Create stars with different positions, sizes and speeds.
    stars = []

    for _ in range(STAR_COUNT):
        brightness = random.choice((110, 160, 220))

        stars.append(
            {
                "x": random.randrange(WIDTH),
                "y": random.randrange(HEIGHT),
                "speed": random.uniform(8, 28),
                "size": random.choice((1, 1, 1, 2)),
                "colour": (
                    brightness,
                    brightness,
                    min(255, brightness + 25),
                ),
            }
        )

    return stars


def update_starfield(stars, elapsed):
    # Move stars slowly downwards.
    for star in stars:
        star["y"] += star["speed"] * elapsed

        # Return stars to the top after they leave the screen.
        if star["y"] > HEIGHT:
            star["y"] = 0
            star["x"] = random.randrange(WIDTH)


def draw_starfield(screen, stars):
    # Draw every star behind the game objects.
    for star in stars:
        pygame.draw.circle(
            screen,
            star["colour"],
            (round(star["x"]), round(star["y"])),
            star["size"],
        )


class Alien(pygame.sprite.Sprite):
    """Parent class shared by each of the three alien types."""

    def __init__(self, x, y, image_name, fallback_colour, points):
        super().__init__()
        self.image = load_alien_image(image_name, fallback_colour)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.points = points


class SquidAlien(Alien):
    def __init__(self, x, y):
        super().__init__(x, y, "Squid.png", (190, 90, 220), 30)


class CrabAlien(Alien):
    def __init__(self, x, y):
        super().__init__(x, y, "Crab.png", (235, 120, 80), 20)


class OctopusAlien(Alien):
    def __init__(self, x, y):
        super().__init__(x, y, "Octopus.png", (90, 180, 235), 10)


class Bullet(pygame.sprite.Sprite):
    """A moving bullet. Negative speed travels up; positive speed travels down."""

    def __init__(self, x, y, speed, colour):
        super().__init__()
        self.image = pygame.Surface((6, 12))
        self.image.fill(colour)
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = speed
        self.position_y = float(self.rect.y)

    def update(self, elapsed):
        self.position_y += self.speed * elapsed
        self.rect.y = round(self.position_y)

        # Remove bullets that have completely left the game window.
        if self.rect.bottom < 0 or self.rect.top > HEIGHT:
            self.kill()


def create_invaders():
    """Create a fleet with three rows: squid, crab and octopus aliens."""
    invaders = pygame.sprite.Group()
    start_x = 100
    start_y = 60

    for column in range(10):
        x = start_x + column * 60
        invaders.add(SquidAlien(x, start_y))
        invaders.add(CrabAlien(x, start_y + 48))
        invaders.add(OctopusAlien(x, start_y + 96))

    return invaders


def create_player():
    """Create the defender at the centre of the bottom of the window."""
    # This rectangle is both the defender's position and collision box.
    player = pygame.Rect(0, 0, 42, 32)
    player.midbottom = (WIDTH // 2, HEIGHT - 24)
    return player


def create_barriers():
    """Create four matching bunker-shaped barriers from removable blocks."""
    barriers = []
    block_size = 8
    barrier_columns = 10
    barrier_width = block_size * barrier_columns
    barrier_y = HEIGHT - 150
    side_margin = 70
    gap = (WIDTH - (2 * side_margin) - (4 * barrier_width)) // 3

    # Each row lists the blocks present in one bunker row. The bottom-centre
    # opening gives the barrier its classic arcade-bunker silhouette.
    bunker_shape = (
        (3, 4, 5, 6),
        (1, 2, 3, 4, 5, 6, 7, 8),
        tuple(range(10)),
        (0, 1, 2, 7, 8, 9),
        (0, 1, 2, 7, 8, 9),
    )

    for barrier_number in range(4):
        start_x = side_margin + barrier_number * (barrier_width + gap)

        for row, columns in enumerate(bunker_shape):
            for column in columns:
                barriers.append(
                    pygame.Rect(
                        start_x + column * block_size,
                        barrier_y + row * block_size,
                        block_size,
                        block_size,
                    )
                )

    return barriers


def get_alien_speed(alien_count):
    """Make the remaining fleet faster as aliens are destroyed."""
    if alien_count > 20:
        return 70
    if alien_count > 10:
        return 105
    if alien_count > 5:
        return 140
    return 180


def update_fleet(invaders, direction, elapsed):
    """Move the whole fleet and reverse it when its outer edge hits a wall."""
    if not invaders:
        return direction

    speed = get_alien_speed(len(invaders))
    movement = direction * speed * elapsed
    left_edge = min(alien.rect.left for alien in invaders)
    right_edge = max(alien.rect.right for alien in invaders)

    if left_edge + movement <= FLEET_MARGIN or right_edge + movement >= WIDTH - FLEET_MARGIN:
        direction *= -1
        for alien in invaders:
            alien.rect.y += INVADER_DROP
    else:
        for alien in invaders:
            alien.rect.x += round(movement)

    return direction


def fire_player_bullet(game):
    """Add one upward-moving player bullet to the game."""
    player = game["player"]
    game["player_bullets"].add(
        Bullet(player.centerx, player.top - 7, -PLAYER_BULLET_SPEED, YELLOW)
    )

    # Play the optional sound effect once for each fired bullet.
    if game["shoot_sound"] is not None:
        game["shoot_sound"].play()


def fire_enemy_bullet(game):
    """Choose a random alien and add one downward-moving enemy bullet."""
    shooter = random.choice(game["invaders"].sprites())
    game["enemy_bullets"].add(
        Bullet(shooter.rect.centerx, shooter.rect.bottom + 7, INVADER_BULLET_SPEED, RED)
    )


def respawn_player(game):
    """Return the player to its starting point after losing one life."""
    player = create_player()
    game["player"] = player
    game["player_x"] = float(player.x)

    # Clear old enemy bullets so the player cannot be instantly hit again.
    game["enemy_bullets"].empty()
    game["respawn_timer"] = RESPAWN_INVULNERABILITY


def hit_barrier(bullet, barriers):
    """Remove one barrier block and return True when a bullet hits it."""
    for block in barriers:
        if bullet.rect.colliderect(block):
            barriers.remove(block)
            bullet.kill()
            return True
    return False


def reset_game(shoot_sound=None):
    """Create all mutable game data for a fresh game or restart."""
    player = create_player()
    return {
        "player": player,
        "player_image": load_defender_image(),
        "shoot_sound": shoot_sound,
        "stars": create_starfield(),
        "player_x": float(player.x),
        "invaders": create_invaders(),
        "fleet_direction": 1,
        "player_bullets": pygame.sprite.Group(),
        "enemy_bullets": pygame.sprite.Group(),
        "barriers": create_barriers(),
        "score": 0,
        "lives": 3,
        "enemy_shot_timer": 0.0,
        "player_shot_timer": 0.0,
        "respawn_timer": 0.0,
        "state": "playing",
    }


def draw_hud(screen, font, game):
    score_label = font.render(f"Score: {game['score']}", True, WHITE)
    lives_label = font.render(f"Lives: {game['lives']}", True, WHITE)
    controls_label = font.render("Move: A/D or arrows   Fire: Space", True, WHITE)

    screen.blit(score_label, (10, 10))
    screen.blit(lives_label, lives_label.get_rect(topright=(WIDTH - 10, 10)))
    screen.blit(controls_label, controls_label.get_rect(midbottom=(WIDTH // 2, HEIGHT - 8)))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Space Invaders")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 30)
    large_font = pygame.font.Font(None, 60)

    shoot_sound = load_audio()
    game = reset_game(shoot_sound)
    running = True

    while running:
        elapsed = clock.tick(FPS) / 1000

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif game["state"] != "playing" and event.key == pygame.K_r:
                    game = reset_game(shoot_sound)

        # The starfield continues moving on win and game-over screens.
        update_starfield(game["stars"], elapsed)

        if game["state"] == "playing":
            player = game["player"]
            keys = pygame.key.get_pressed()

            # The defender can move but cannot lose another life briefly after respawning.
            game["respawn_timer"] = max(0.0, game["respawn_timer"] - elapsed)

            direction = int(keys[pygame.K_RIGHT] or keys[pygame.K_d])
            direction -= int(keys[pygame.K_LEFT] or keys[pygame.K_a])
            game["player_x"] += direction * PLAYER_SPEED * elapsed
            game["player_x"] = max(0, min(game["player_x"], WIDTH - player.width))
            player.x = round(game["player_x"])

            # Holding Space fires repeatedly, but the timer limits its firing rate.
            if keys[pygame.K_SPACE]:
                game["player_shot_timer"] -= elapsed
                if game["player_shot_timer"] <= 0:
                    fire_player_bullet(game)
                    game["player_shot_timer"] = PLAYER_SHOT_INTERVAL
            else:
                game["player_shot_timer"] = 0.0

            game["fleet_direction"] = update_fleet(
                game["invaders"], game["fleet_direction"], elapsed
            )

            # A random alien fires at a regular interval.
            game["enemy_shot_timer"] += elapsed
            if game["invaders"] and game["enemy_shot_timer"] >= INVADER_SHOT_INTERVAL:
                fire_enemy_bullet(game)
                game["enemy_shot_timer"] = 0.0

            game["player_bullets"].update(elapsed)
            game["enemy_bullets"].update(elapsed)

            # Player bullets damage barriers first, then can destroy one alien.
            for bullet in game["player_bullets"].sprites():
                if hit_barrier(bullet, game["barriers"]):
                    continue

                hit_alien = pygame.sprite.spritecollideany(bullet, game["invaders"])
                if hit_alien:
                    game["score"] += hit_alien.points
                    hit_alien.kill()
                    bullet.kill()

            # Enemy bullets damage barriers first, then can damage the defender.
            for bullet in game["enemy_bullets"].sprites():
                if hit_barrier(bullet, game["barriers"]):
                    continue

                if (
                    bullet.rect.colliderect(player)
                    and game["respawn_timer"] <= 0
                ):
                    bullet.kill()
                    game["lives"] -= 1

                    if game["lives"] <= 0:
                        game["state"] = "game_over"
                    else:
                        respawn_player(game)

                    # One collision frame can remove no more than one life.
                    break

            # Invaders reaching the defender's height is also a loss.
            if any(alien.rect.bottom >= player.top for alien in game["invaders"]):
                game["state"] = "game_over"
            elif not game["invaders"]:
                game["state"] = "won"

        screen.fill(BG)
        draw_starfield(screen, game["stars"])

        # Four barriers diminish block-by-block whenever either side hits them.
        # The dark outline and occasional mint tile match the defender palette.
        for block in game["barriers"]:
            pygame.draw.rect(screen, DARK_GREEN, block)
            block_colour = MINT if (block.x // 8 + block.y // 8) % 13 == 0 else GREEN
            pygame.draw.rect(screen, block_colour, block.inflate(-2, -2))

        game["invaders"].draw(screen)
        game["player_bullets"].draw(screen)
        game["enemy_bullets"].draw(screen)

        # Blink the defender during its short invulnerability period.
        blinking = (pygame.time.get_ticks() // 100) % 2 == 0
        if game["respawn_timer"] <= 0 or blinking:
            screen.blit(game["player_image"], game["player"].topleft)

        draw_hud(screen, font, game)

        if game["state"] in ("won", "game_over"):
            message = "You win!" if game["state"] == "won" else "Game over"
            colour = GREEN if game["state"] == "won" else RED
            title = large_font.render(message, True, colour)
            restart = font.render("Press R to play again", True, WHITE)
            screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))
            screen.blit(restart, restart.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 30)))

        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()