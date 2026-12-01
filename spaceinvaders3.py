import pygame
import random

pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Catch the Block")
clock = pygame.time.Clock()

# Player setup (White rectangle at the bottom)
player = pygame.Rect(375, 520, 60, 20)

# Falling target setup (Red square)
target = pygame.Rect(random.randint(0, 770), 0, 30, 30)
score = 0

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Move player with Left/Right arrow keys
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and player.left > 0:
        player.x -= 8
    if keys[pygame.K_RIGHT] and player.right < 800:
        player.x += 8

    # Make target fall
    target.y += 5
    if target.top > 600:
        target.topleft = (random.randint(0, 770), 0)

    # Check if player caught the target
    if player.colliderect(target):
        score += 1
        pygame.display.set_caption(f"Catch the Block - Score: {score}")
        target.topleft = (random.randint(0, 770), 0)

    # Draw everything
    screen.fill((20, 20, 30))                 # Dark blue-grey background
    pygame.draw.rect(screen, (255, 255, 255), player) # Player
    pygame.draw.rect(screen, (255, 80, 80), target)   # Target

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
