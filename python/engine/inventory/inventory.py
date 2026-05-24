from typing import List, Optional
from dataclasses import dataclass, field

@dataclass
class Item:
    id: int
    name: str
    quantity: int = 1

class Inventory:
    def __init__(self, capacity: int = 36):
        self.capacity: int = capacity
        self.items: List[Optional[Item]] = [None] * capacity

    def add_item(self, item: Item) -> bool:
        for i in range(self.capacity):
            if self.items[i] is None:
                self.items[i] = item
                return True
            elif self.items[i].id == item.id:
                self.items[i].quantity += item.quantity
                return True
        return False

    def remove_item(self, item_id: int, quantity: int = 1) -> bool:
        for i in range(self.capacity):
            if self.items[i] is not None and self.items[i].id == item_id:
                if self.items[i].quantity >= quantity:
                    self.items[i].quantity -= quantity
                    if self.items[i].quantity == 0:
                        self.items[i] = None
                    return True
        return False

    def get_item(self, item_id: int) -> Optional[Item]:
        for item in self.items:
            if item is not None and item.id == item_id:
                return item
        return None

    def is_full(self) -> bool:
        return all(item is not None for item in self.items)

    def clear(self):
        self.items = [None] * self.capacity

    def __str__(self):
        return ', '.join(str(item) for item in self.items if item is not None) or "Empty"