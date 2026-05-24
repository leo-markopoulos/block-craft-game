from dataclasses import dataclass, asdict
import json
import os

@dataclass
class GameState:
    world_seed: int
    modified_chunks: list
    player_position: tuple
    inventory: dict
    time_of_day: float

class Serializer:
    @staticmethod
    def save_game(state: GameState, file_path: str) -> None:
        with open(file_path, 'w') as file:
            json.dump(asdict(state), file)

    @staticmethod
    def load_game(file_path: str) -> GameState:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"No save file found at {file_path}")
        
        with open(file_path, 'r') as file:
            data = json.load(file)
            return GameState(
                world_seed=data['world_seed'],
                modified_chunks=data['modified_chunks'],
                player_position=tuple(data['player_position']),
                inventory=data['inventory'],
                time_of_day=data['time_of_day']
            )