import pygame
import sys
import random

pygame.init()

width = 800
height = 600

screen = pygame.display.set_mode((width, height))
pygame.display.set_caption("Space Invaders")

clock = pygame.time.Clock()

speed = 2
drop_distance = 10


class alien(pygame.sprite.Sprite):

    alien_width = 40
    alien_height = 30

    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.Surface(
            (self.alien_width, self.alien_height)
        )

        self.rect = self.image.get_rect(
            topleft=(x, y)
        )

    def update(self, dx):
        self.rect.x += dx


class squid_alien(alien):

    def __init__(self, x, y):
        super().__init__(x, y)

        self.image = pygame.image.load(
            "squid.png"
        ).convert_alpha()


class crab_alien(alien):

    def __init__(self, x, y):
        super().__init__(x, y)

        self.image = pygame.image.load(
            "crab.png"
        ).convert_alpha()


class octopus_alien(alien):

    def __init__(self, x, y):
        super().__init__(x, y)

        self.image = pygame.image.load(
            "octopus.png"
        ).convert_alpha()


class enemy_bullet(pygame.sprite.Sprite):

    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.Surface(
            (4, 12)
        )

        self.image.fill(
            (255, 255, 255)
        )

        self.rect = self.image.get_rect(
            center=(x, y)
        )

        self.speed = 5

    def update(self):

        self.rect.y += self.speed

        if self.rect.top > height:
            self.kill()


class player_bullet(pygame.sprite.Sprite):

    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.Surface(
            (4, 12)
        )

        self.image.fill(
            (255, 255, 0)
        )

        self.rect = self.image.get_rect(
            center=(x, y)
        )

        self.speed = -8

    def update(self):

        self.rect.y += self.speed

        if self.rect.bottom < 0:
            self.kill()


class player(pygame.sprite.Sprite):

    def __init__(self):
        super().__init__()

        self.image = pygame.Surface(
            (40, 30)
        )

        self.image.fill(
            (0, 255, 0)
        )

        self.rect = self.image.get_rect(
            midbottom=(width // 2, height - 20)
        )

        self.speed = 5


def get_alien_speed():

    alien_count = len(aliens)

    if alien_count > 20:
        return 2

    elif alien_count > 10:
        return 3

    elif alien_count > 5:
        return 4

    else:
        return 6


aliens = pygame.sprite.Group()
enemy_bullets = pygame.sprite.Group()
player_bullets = pygame.sprite.Group()

player_ship = player()

score = 0
lives = 3

font = pygame.font.Font(None, 36)

start_x = 50
start_y = 50

for col in range(10):

    aliens.add(
        squid_alien(
            start_x + col * 60,
            start_y
        )
    )

    aliens.add(
        crab_alien(
            start_x + col * 60,
            start_y + 50
        )
    )

    aliens.add(
        octopus_alien(
            start_x + col * 60,
            start_y + 100
        )
    )

direction = speed

alien_shoot_event = pygame.USEREVENT + 1
player_shoot_event = pygame.USEREVENT + 2

pygame.time.set_timer(
    alien_shoot_event,
    1000
)

pygame.time.set_timer(
    player_shoot_event,
    200
)

while True:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == alien_shoot_event:

            if len(aliens) > 0:

                shooter = random.choice(
                    aliens.sprites()
                )

                enemy_bullets.add(
                    enemy_bullet(
                        shooter.rect.centerx,
                        shooter.rect.bottom
                    )
                )

        if event.type == player_shoot_event:

            keys = pygame.key.get_pressed()

            if keys[pygame.K_SPACE]:

                player_bullets.add(
                    player_bullet(
                        player_ship.rect.centerx,
                        player_ship.rect.top
                    )
                )

    keys = pygame.key.get_pressed()

    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player_ship.rect.x -= player_ship.speed

    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player_ship.rect.x += player_ship.speed

    if player_ship.rect.left < 0:
        player_ship.rect.left = 0

    if player_ship.rect.right > width:
        player_ship.rect.right = width

    current_speed = get_alien_speed()

    if direction > 0:
        direction = current_speed
    else:
        direction = -current_speed

    hit_edge = False

    for current_alien in aliens:

        if (
            current_alien.rect.right >= width - 10
            or
            current_alien.rect.left <= 10
        ):
            hit_edge = True
            break

    if hit_edge:

        direction = -direction

        for current_alien in aliens:

            current_alien.rect.y += (
                drop_distance
            )

    aliens.update(direction)

    enemy_bullets.update()
    player_bullets.update()

    destroyed = pygame.sprite.groupcollide(
        aliens,
        player_bullets,
        True,
        True
    )

    score += len(destroyed) * 10

    player_hits = pygame.sprite.spritecollide(
        player_ship,
        enemy_bullets,
        True
    )

    if player_hits:

        lives -= 1

        if lives <= 0:

            print("game over")
            pygame.quit()
            sys.exit()

    if len(aliens) == 0:

        print("you win")
        pygame.quit()
        sys.exit()

    for current_alien in aliens:

        if current_alien.rect.bottom >= height:

            print("game over")
            pygame.quit()
            sys.exit()

    screen.fill((0, 0, 0))

    aliens.draw(screen)
    enemy_bullets.draw(screen)
    player_bullets.draw(screen)

    screen.blit(
        player_ship.image,
        player_ship.rect
    )

    score_text = font.render(
        f"Score: {score}",
        True,
        (255, 255, 255)
    )

    lives_text = font.render(
        f"Lives: {lives}",
        True,
        (255, 255, 255)
    )

    screen.blit(
        score_text,
        (10, 10)
    )

    screen.blit(
        lives_text,
        (680, 10)
    )

    pygame.display.flip()

    clock.tick(60)