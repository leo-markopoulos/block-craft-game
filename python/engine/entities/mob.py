from dataclasses import dataclass
from engine.entities.entity import Entity
from engine.physics.collision import Collision

@dataclass
class Mob(Entity):
    health: int = 10
    speed: float = 1.0
    is_alive: bool = True

    def update(self, delta_time: float):
        if self.is_alive:
            self.move(delta_time)
            self.check_health()

    def move(self, delta_time: float):
        # Implement basic movement logic for the mob
        pass

    def check_health(self):
        if self.health <= 0:
            self.is_alive = False
            self.on_death()

    def on_death(self):
        # Handle mob death (e.g., drop items, remove from world)
        pass

    def render(self):
        # Implement rendering logic for the mob
        pass

    def collide(self, other: Entity) -> Collision:
        # Implement collision detection with other entities
        pass