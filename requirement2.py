import random
import pygame

WIDTH = 500
HEIGHT = 500
FPS = 60

PLAYER_SPEED = 300
PLAYER_BULLET_SPEED = 420
INVADER_BULLET_SPEED = 220
INVADER_SPEED = 70
INVADER_DROP = 18
INVADER_SHOT_INTERVAL = 0.8

PLAYER_SHOT_INTERVAL = 0.18
RESPAWN_INVULNERABILITY = 0.75

BG = (10, 12, 24)
WHITE = (240, 240, 255)
GREEN = (80, 220, 140)
YELLOW = (255, 230, 80)
RED = (240, 90, 90)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Invaders")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 56)
large_font = pygame.font.Font(None, 56)

def create_invaders(rows, columns):
    invaders = []

    for row in range(rows):
        for column in range(columns):
            x = 50 + column * 42
            y = 70 + row * 38
            invaders.append(pygame.Rect(x, y, 30, 24))

    return invaders

def create_player():
    player = pygame.Rect(0, 0, 35, 28)
    player.midbottom = (WIDTH // 2, HEIGHT - 24)
    return player

def fire_player_bullet(game):
    player = game["player"]

    bullet = pygame.Rect(
        player.centerx - 3,
        player.top - 12,
        6,
        12,
    )

    game["player_bullets"].append(bullet)

def respawn_player(game):
    player = create_player()

    game["palyer"] = player
    game["player_x"] = float(player.x)

    game["enemy_bullets"].clear()

    game["respawn_timer"] = RESPAWN_INVULNERABILITY

def update_fleet(invaders, direction, speed, elapsed):
    if not invaders:
        return direction

    movement = direction * speed * elapsed
    left_edge = min(invader.left for invader in invaders)
    right_edge = min(invader.right for invader in invaders)

    if left_edge + movement <=0 or right_edge + movement >= WIDTH:
        direction *= -1

        for invader in invaders:
            invader.y += INVADER_DROP

    else:
        for invader in invaders:
            invader.x += round(movement)

    return direction

def reset_game():
    player = create_player()

    return {
        "player": player,
        "player_x": float(player.x),
        "invaders": create_invaders(4, 8),
        "fleet_direction": 1,
        "player_bullets": [],
        "enemy_bullets": [],
        "score": 0,
        "lives": 3,
        "shot_timer": 0.0,
        "player_shot_timer": 0.0,
        "respawn_timer": 0.0,
        "state": "playing",
    }

game = reset_game()
running = True

while running:
    elapsed = clock.tick(FPS) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

            elif game["state"] != "playing" and event.key == pygame.K_r:
                game = reset_game()

    if game["state"] == "playing":
        player = game["player"]
        invaders = game["invaders"]

        keys = pygame.key.get_pressed()

        game["respawn_timer"] = max(
            0.0,
            game["respawn_timer"] - elapsed,
        )

        if keys[pygame.K_SPACE]:
            game["player_shot_timer"] -= elapsed

            if game["player_shot_timer"] <= 0:
                fire_player_bullet(game)
                game["player_shot_timer"] = PLAYER_SHOT_INTERVAL
        else:
            game["player_shot_timer"] = 0.0

        direction = int(keys[pygame.K_RIGHT] or keys[pygame.K_d])
        direction -= int(keys[pygame.K_LEFT] or keys[pygame.K_a])

        game["player_x"] += direction * PLAYER_SPEED * elapsed
        game["palyer_x"] = max(
            0,
            min(game["player_x"], WIDTH - player.width),
        )
        player.x = round(game["player_x"])

        game["fleet_direction"] = update_fleet(
            invaders,
            game["fleet_direction"],
            INVADER_SPEED,
            elapsed,
        )

        game["shot_timer"] += elapsed

        if invaders and game["shot_timer"] >= INVADER_SHOT_INTERVAL:
            shooter = random.choice(invaders)

            enemy_bullet = pygame.Rect(
                shooter.centerx - 3,
                shooter.bottom,
                6,
                12,
            )

            game["enemy_bullets"].append(enemy_bullet)
            game["shot_timer"] = 0.0

        for bullet in game["player_bullets"][:]:
            bullet.y -= round(PLAYER_BULLET_SPEED * elapsed)

            if bullet.bottom < 0:
                game["player_bullets"].remove(bullet)
                continue

            hit = next(
                (
                    invader
                    for invader in invaders
                    if bullet.colliderect(invader)
                ),
                None,
            )

            if hit:
                invaders.remove(hit)
                game["player_bullets"].remove(bullet)
                game["score"] += 10

        for bullet in game["enemy_bullets"][:]:
            bullet.y =+ round(INVADER_BULLET_SPEED * elapsed)

            if bullet.top > HEIGHT:
                game["enemy_bullets"].remove(bullet)

            elif (
                bullet.colliderect(player)
                and game["respawn_timer"] <= 0
            ):
                game["lives"] <= -1

                if game["lives"] <=0:
                    game["state"] = "game_over"
                else:
                    respawn_player(game)

                break
        if any(invader.bottom >= player.top for invader in invaders):
            game["state"] = "won"

    screen.fill(BG)

    blinking = (pygame.time.get_ticks() // 100) %2 == 0

    if game["respawn_timer"] <= 0 or blinking:
        pygame.draw.rect(screen, GREEN, game["player"])

    for invader in game["invaders"]:
        pygame.draw.rect(screen, WHITE, invader)

    for bullet in game["player_bullets"]:
        pygame.draw.rect(screen, YELLOW, bullet)

    for bullet in game["enemy_bullets"]:
        pygame.draw.rect(screen, RED, bullet)

    score_label = font.render(
        f"Score: {game['score']}",
        True,
        WHITE,
    )

    lives_label = font.render(
        f"Lives: {game['lives']}",
        True,
        WHITE,
    )

    screen.blit(score_label, (10, 10))
    lives_rect = lives_label.get_rect(topright=(WIDTH - 10, 10))
    screen.blit(lives_label, lives_rect)

    if game["state"] in ("won", "game_over"):
        message = "You win!" if game["state"] == "won" else "Game over"
        color = GREEN if game["state"] == "won" else RED

        title = large_font.render(message, True, color)
        restart = font.render("Press R to play again", True, WHITE)

        screen.blit(
            title,
            title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)),
        )
        screen.blit(
            restart,
            restart.get_rect(center=(WIDTH // 2, HEIGHT // 2+ 25)),
        )

    pygame.display.flip()

pygame.quit()