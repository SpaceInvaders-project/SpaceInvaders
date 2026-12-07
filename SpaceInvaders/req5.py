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

class alien(pygame.sprite.Sprite):   #parent class for all alien types

    alien_width = 40
    alien_height = 30

    def __init__(self, x, y,): #initialises sprite
        super().__init__()

        self.image = pygame.Surface(   #creates sprite
            (self.alien_width, self.alien_height)
        )

        self.rect = self.image.get_rect(  #creates collision box
            topleft=(x, y)
        )

    def update(self, dx):
        self.rect.x += dx


class squid_alien(alien):
    def __init__(self, x, y): 
        super().__init__(x, y, (0, 255, 0)) #inherit from alien class
        self.image = pygame.image.load("squid.png").convert_alpha() #loads squid sprite(image)



class crab_alien(alien):
    def __init__(self, x, y):
            super().__init__(x, y, (0, 255, 0)) #inherit from alien class
            self.image = pygame.image.load("crab.png").convert_alpha() #loads crab sprite(image)




class octopus_alien(alien):
    def __init__(self, x, y): #inherit from alien class
            super().__init__(x, y, (0, 255, 0))
            self.image = pygame.image.load("octopus.png").convert_alpha() #loads octopus sprite(image)

    

class bullet(pygame.sprite.Sprite):

    def __init__(self, x, y):
        super().__init__()

        self.image = pygame.Surface( #creates the bullet dimensions
            (4, 12)
        )

        self.image.fill(  #fills in the bullet
            (255, 255, 255)
        )

        self.rect = self.image.get_rect( #bullet position
            center=(x, y)
        )

        self.speed = 5 #bullet initial speed

    def update(self):

        self.rect.y += self.speed  #moves the bullet downwards

        if self.rect.top > height: #removes bullets if it leaves the screen
            self.kill()


def get_alien_speed():

    alien_count = len(aliens)  #calculates alien speed based on remaining aliens

    if alien_count > 20:
        return 2

    elif alien_count > 10:
        return 3

    elif alien_count > 5:
        return 4

    else:
        return 6


aliens = pygame.sprite.Group()  #sprite groups (groups all aliens etc)
enemy_bullets = pygame.sprite.Group()

start_x = 50  #formation starting position
start_y = 50

for col in range(10): #creates three rows of aliens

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

direction = speed ##initial movement direction

alien_shoot_event = pygame.USEREVENT + 1 #event used for alien shooting

pygame.time.set_timer(  #activates shooting event every second
    alien_shoot_event,
    1000
)

while True:  #main loop

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == alien_shoot_event: #alien shoots everytime event occurs

            if len(aliens) > 0:

                shooter = random.choice( #selects random alien
                    aliens.sprites()
                )

                new_bullet = bullet(  #places bullet below the alien
                    shooter.rect.centerx,
                    shooter.rect.bottom
                )

                enemy_bullets.add(  #adds bullet to sprite group
                    new_bullet
                )

    current_speed = get_alien_speed() #updates speed based on remaining aliens

    if direction > 0:
        direction = current_speed
    else:
        direction = -current_speed

    hit_edge = False

    for current_alien in aliens:

        if ( #checks if alien hits edge of screen(border)
            current_alien.rect.right >= width - 10
            or
            current_alien.rect.left <= 10
        ):
            hit_edge = True
            break

    if hit_edge:  #reverses direction if hit

        direction = -direction

        for current_alien in aliens: #moves alien down set distance

            current_alien.rect.y += (
                drop_distance
            )

    aliens.update(direction) #moves alien

    enemy_bullets.update()  #moves bulelt

    if len(aliens) == 0: #condition for win

        print("you win")

        pygame.quit()
        sys.exit()

    # lose condition

    for current_alien in aliens: #condition for loss

        if current_alien.rect.bottom >= height:

            print("game over")

            pygame.quit()
            sys.exit()

    screen.fill((0, 0, 0))

    aliens.draw(screen)

    enemy_bullets.draw(screen)

    pygame.display.flip()
    clock.tick(60)
