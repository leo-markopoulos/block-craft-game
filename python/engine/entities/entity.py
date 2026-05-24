from dataclasses import dataclass
from typing import Any

@dataclass
class Entity:
    """Base class for all game entities."""
    position: Any
    rotation: Any
    scale: Any

    def update(self, delta_time: float) -> None:
        """Update the entity's state."""
        pass

    def render(self) -> None:
        """Render the entity."""
        pass

    def on_collision(self, other: 'Entity') -> None:
        """Handle collision with another entity."""
        pass