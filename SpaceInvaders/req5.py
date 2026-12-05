import pygame
import sys
import random

pygame.init()

width = 800
height = 600

screen = pygame.display.set_mode((width, height))
clock = pygame.time.Clock()

speed = 2  #alien speed
drop_distance = 10 #alien drop distance


class alien(pygame.sprite.Sprite):   #mother class for aliens

    alien_width = 40
    alien_height = 30

    def __init__(self, x, y, colour):
        super().__init__()

        self.image = pygame.Surface(
            (self.alien_width, self.alien_height)
        )

        self.image.fill(colour)

        self.rect = self.image.get_rect(
            topleft=(x, y)
        )

    def update(self, dx):
        self.rect.x += dx


class squid_alien(alien):
    def __init__(self, x, y):
        super().__init__(x, y, (0, 255, 0))
        self.image = pygame.image.load("squid.png").convert_alpha()



class crab_alien(alien):
    def __init__(self, x, y):
            super().__init__(x, y, (0, 255, 0))
            self.image = pygame.image.load("crab.png").convert_alpha()




class octopus_alien(alien):
    def __init__(self, x, y):
            super().__init__(x, y, (0, 255, 0))
            self.image = pygame.image.load("octopus.png").convert_alpha()

    

class bullet(pygame.sprite.Sprite):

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

pygame.time.set_timer(
    alien_shoot_event,
    1000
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

                new_bullet = bullet(
                    shooter.rect.centerx,
                    shooter.rect.bottom
                )

                enemy_bullets.add(
                    new_bullet
                )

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

    # win condition

    if len(aliens) == 0:

        print("you win")

        pygame.quit()
        sys.exit()

    # lose condition

    for current_alien in aliens:

        if current_alien.rect.bottom >= height:

            print("game over")

            pygame.quit()
            sys.exit()

    screen.fill((0, 0, 0))

    aliens.draw(screen)

    enemy_bullets.draw(screen)

    pygame.display.flip()

    clock.tick(60)