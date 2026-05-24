from typing import Any, Dict, List
import json
import os

class SaveManager:
    def __init__(self, save_directory: str):
        self.save_directory = save_directory
        os.makedirs(self.save_directory, exist_ok=True)

    def save_game(self, world_data: Dict[str, Any], player_data: Dict[str, Any], time_of_day: float) -> None:
        save_data = {
            "world": world_data,
            "player": player_data,
            "time_of_day": time_of_day
        }
        save_file_path = os.path.join(self.save_directory, "save.json")
        with open(save_file_path, 'w') as save_file:
            json.dump(save_data, save_file)

    def load_game(self) -> Dict[str, Any]:
        save_file_path = os.path.join(self.save_directory, "save.json")
        if not os.path.exists(save_file_path):
            raise FileNotFoundError("Save file not found.")
        
        with open(save_file_path, 'r') as save_file:
            save_data = json.load(save_file)
        
        return save_data

    def delete_save(self) -> None:
        save_file_path = os.path.join(self.save_directory, "save.json")
        if os.path.exists(save_file_path):
            os.remove(save_file_path)