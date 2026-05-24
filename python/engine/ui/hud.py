from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class HUD:
    health: int = 100
    hunger: int = 100
    inventory_slots: int = 9
    hotbar_slots: int = 5
    selected_item: Optional[int] = None
    debug_mode: bool = False
    messages: List[str] = field(default_factory=list)

    def update_health(self, amount: int):
        self.health = max(0, min(100, self.health + amount))

    def update_hunger(self, amount: int):
        self.hunger = max(0, min(100, self.hunger + amount))

    def select_item(self, index: int):
        if 0 <= index < self.hotbar_slots:
            self.selected_item = index

    def add_message(self, message: str):
        self.messages.append(message)
        if len(self.messages) > 5:  # Limit to last 5 messages
            self.messages.pop(0)

    def toggle_debug_mode(self):
        self.debug_mode = not self.debug_mode

    def render(self):
        # Placeholder for rendering logic
        pass

    def clear_messages(self):
        self.messages.clear()