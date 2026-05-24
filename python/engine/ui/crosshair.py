from pyglet import graphics, window

class Crosshair:
    def __init__(self, window: window.Window):
        self.window = window
        self.crosshair_size = 10
        self.crosshair_color = (1.0, 1.0, 1.0, 1.0)  # White color

    def draw(self):
        # Calculate the center of the window
        center_x = self.window.width // 2
        center_y = self.window.height // 2

        # Draw the crosshair as two intersecting lines
        graphics.draw(2, graphics.GL_LINES,
                      ('v2f', (center_x - self.crosshair_size, center_y,
                                center_x + self.crosshair_size, center_y)),
                      ('c4f', self.crosshair_color * 2))

        graphics.draw(2, graphics.GL_LINES,
                      ('v2f', (center_x, center_y - self.crosshair_size,
                                center_x, center_y + self.crosshair_size)),
                      ('c4f', self.crosshair_color * 2))