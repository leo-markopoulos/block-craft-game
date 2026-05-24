from typing import List, Callable

class Menu:
    def __init__(self):
        self.options: List[str] = ["Start Game", "Load Game", "Settings", "Exit"]
        self.selected_index: int = 0
        self.on_select: Callable[[str], None] = lambda option: None

    def display(self):
        print("\nMain Menu")
        for index, option in enumerate(self.options):
            prefix = "-> " if index == self.selected_index else "   "
            print(f"{prefix}{option}")

    def navigate_up(self):
        self.selected_index = (self.selected_index - 1) % len(self.options)

    def navigate_down(self):
        self.selected_index = (self.selected_index + 1) % len(self.options)

    def select(self):
        selected_option = self.options[self.selected_index]
        self.on_select(selected_option)

    def set_on_select(self, callback: Callable[[str], None]):
        self.on_select = callback

    def reset(self):
        self.selected_index = 0