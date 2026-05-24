from typing import List, Optional

class Hotbar:
    def __init__(self, size: int = 9):
        self.size: int = size
        self.slots: List[Optional[str]] = [None] * size
        self.selected_index: int = 0

    def select_slot(self, index: int):
        if 0 <= index < self.size:
            self.selected_index = index

    def get_selected_item(self) -> Optional[str]:
        return self.slots[self.selected_index]

    def set_item(self, index: int, item: str):
        if 0 <= index < self.size:
            self.slots[index] = item

    def remove_item(self, index: int):
        if 0 <= index < self.size:
            self.slots[index] = None

    def swap_items(self, index1: int, index2: int):
        if 0 <= index1 < self.size and 0 <= index2 < self.size:
            self.slots[index1], self.slots[index2] = self.slots[index2], self.slots[index1]

    def __str__(self):
        return f"Hotbar(selected_index={self.selected_index}, slots={self.slots})"