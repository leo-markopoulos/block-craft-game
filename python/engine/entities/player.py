from engine.entities.entity import Entity
from engine.physics.collision import Collision
from engine.physics.raycast import Raycast
from engine.utils.math_utils import Vector3

class Player(Entity):
    def __init__(self, position: Vector3, speed: float = 5.0):
        super().__init__(position)
        self.speed = speed
        self.jump_strength = 10.0
        self.gravity = -9.81
        self.velocity = Vector3(0.0, 0.0, 0.0)
        self.is_jumping = False
        self.reach_distance = 5.0

    def move(self, direction: Vector3, delta_time: float):
        self.velocity.x = direction.x * self.speed
        self.velocity.z = direction.z * self.speed
        self.position += self.velocity * delta_time

    def jump(self):
        if not self.is_jumping:
            self.velocity.y = self.jump_strength
            self.is_jumping = True

    def apply_gravity(self, delta_time: float):
        if self.is_jumping:
            self.velocity.y += self.gravity * delta_time
            if self.position.y <= 0:  # Assuming ground level is y=0
                self.position.y = 0
                self.is_jumping = False
                self.velocity.y = 0

    def interact(self, world):
        raycast_result = Raycast(self.position, self.get_look_direction(), self.reach_distance).cast(world)
        if raycast_result.hit:
            block = raycast_result.block
            # Handle block interaction (e.g., breaking or placing)
            self.handle_block_interaction(block)

    def get_look_direction(self) -> Vector3:
        # Implement camera direction based on player view
        pass

    def handle_block_interaction(self, block):
        # Implement block placement or destruction logic
        pass

    def update(self, delta_time: float, world):
        self.apply_gravity(delta_time)
        # Additional update logic (e.g., movement, interactions)
        self.interact(world)