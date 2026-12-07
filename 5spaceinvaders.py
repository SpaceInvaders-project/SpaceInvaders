def create_barriers():
    barriers = []
    block_size = 8
    barrier_y = HEIGHT - 130

    for barrier_number in range(4):
        start_x = 42 + barrier_number * 116

        for row in range(5):
            for column in range(8):
                barriers.append(
                    pygame.Rect(
                        start_x + column * block_size,
                        barrier_y + row * block_size,
                        block_size,
                        block_size,
                    )
                )

    return barriers


"barriers": create_barriers(),


hit_barrier = next(
    (block for block in game["barriers"] if bullet.colliderect(block)),
    None,
)
if hit_barrier:
    game["barriers"].remove(hit_barrier)
    game["player_bullets"].remove(bullet)
    continue


hit_barrier = next(
    (block for block in game["barriers"] if bullet.colliderect(block)),
    None,
)
if hit_barrier:
    game["barriers"].remove(hit_barrier)
    game["enemy_bullets"].remove(bullet)
    continue


for block in game["barriers"]:
    pygame.draw.rect(screen, GREEN, block)