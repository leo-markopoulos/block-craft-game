from typing import List
import pyglet
from engine.inventory.inventory import Inventory

class InventoryUI:
    def __init__(self, inventory: Inventory):
        self.inventory = inventory
        self.window = pyglet.window.Window(width=800, height=600, caption="Inventory")
        self.batch = pyglet.graphics.Batch()
        self.labels = []
        self.create_ui_elements()

    def create_ui_elements(self):
        for index, item in enumerate(self.inventory.items):
            label = pyglet.text.Label(
                text=f"{item.name} x{item.quantity}",
                x=50,
                y=550 - index * 30,
                batch=self.batch
            )
            self.labels.append(label)

    def draw(self):
        self.window.clear()
        self.batch.draw()

    def update(self, dt: float):
        self.create_ui_elements()  # Update UI elements if inventory changes

    def run(self):
        pyglet.clock.schedule_interval(self.update, 1/60.0)
        pyglet.app.run()