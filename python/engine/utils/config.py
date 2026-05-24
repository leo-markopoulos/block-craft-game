from dataclasses import dataclass
from typing import Any, Dict

@dataclass
class Config:
    """Configuration settings for the voxel sandbox game."""
    window_width: int = 800
    window_height: int = 600
    title: str = "Voxel Sandbox"
    max_chunks: int = 100
    chunk_size: int = 16
    render_distance: int = 5
    seed: int = 42
    day_night_cycle: bool = True
    gravity: float = 9.81
    player_speed: float = 5.0
    jump_height: float = 2.0
    fov: float = 75.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert the configuration to a dictionary."""
        return {
            "window_width": self.window_width,
            "window_height": self.window_height,
            "title": self.title,
            "max_chunks": self.max_chunks,
            "chunk_size": self.chunk_size,
            "render_distance": self.render_distance,
            "seed": self.seed,
            "day_night_cycle": self.day_night_cycle,
            "gravity": self.gravity,
            "player_speed": self.player_speed,
            "jump_height": self.jump_height,
            "fov": self.fov,
        }

    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'Config':
        """Create a Config instance from a dictionary."""
        return cls(
            window_width=config_dict.get("window_width", cls.window_width),
            window_height=config_dict.get("window_height", cls.window_height),
            title=config_dict.get("title", cls.title),
            max_chunks=config_dict.get("max_chunks", cls.max_chunks),
            chunk_size=config_dict.get("chunk_size", cls.chunk_size),
            render_distance=config_dict.get("render_distance", cls.render_distance),
            seed=config_dict.get("seed", cls.seed),
            day_night_cycle=config_dict.get("day_night_cycle", cls.day_night_cycle),
            gravity=config_dict.get("gravity", cls.gravity),
            player_speed=config_dict.get("player_speed", cls.player_speed),
            jump_height=config_dict.get("jump_height", cls.jump_height),
            fov=config_dict.get("fov", cls.fov),
        )