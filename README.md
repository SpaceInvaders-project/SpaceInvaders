Space Invaders Group Project

This python/pygame project combines three Space Invaders game requirements: alien behaviour, defender gameplay and destructible barriers.

Controls

Key Action Left/Right arrows or A/D Move the defender Space Fire continuously R Restart after winning or losing Escape Quit

Requirement implementation

Requirement 1 - Alien array, movement and firing

The game creates three alien types: squid, crab and octopus. The alien fleet moves from side to side, drops when it reaches a screen edge, and fires at random intervals. Its speed increases as fewer aliens remain.

Requirement 2 - Defender/player

The defender moves left and right and fires repeated bullets. Player bullets use collision detection to destroy invaders and increase the score. Enemy bullets reduce defender's lives. If a life remains, the defender respawns at the bottom centre, otherwise the game ends.

Requirement 3 - Four green barriers

Four bunker-shaped green barriers are made from removable blocks. Both player bullets and enemy bullets remove one block when they collide with a barrier, so each barrier diminishes over time.
