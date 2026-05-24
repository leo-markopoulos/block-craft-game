from typing import List
import random
from engine.entities.mob import Mob

class AI:
    def __init__(self, mob: Mob):
        self.mob = mob

    def update(self):
        """Update the AI behavior for the mob."""
        if self.mob.is_idle():
            self.idle_behavior()
        else:
            self.move_towards_player()

    def idle_behavior(self):
        """Define idle behavior for the mob."""
        # Randomly wander around
        self.mob.velocity = (random.uniform(-1, 1), 0, random.uniform(-1, 1))

    def move_towards_player(self):
        """Move the mob towards the player."""
        player_position = self.mob.get_player_position()
        direction = (
            player_position[0] - self.mob.position[0],
            player_position[1] - self.mob.position[1],
            player_position[2] - self.mob.position[2]
        )
        distance = self.calculate_distance(direction)
        if distance > 0:
            normalized_direction = (
                direction[0] / distance,
                direction[1] / distance,
                direction[2] / distance
            )
            self.mob.velocity = (
                normalized_direction[0] * self.mob.speed,
                normalized_direction[1] * self.mob.speed,
                normalized_direction[2] * self.mob.speed
            )

    @staticmethod
    def calculate_distance(direction: List[float]) -> float:
        """Calculate the distance from the mob to the player."""
        return (direction[0] ** 2 + direction[1] ** 2 + direction[2] ** 2) ** 0.5