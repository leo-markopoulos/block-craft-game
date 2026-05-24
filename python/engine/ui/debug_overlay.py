from dataclasses import dataclass
import time

@dataclass
class DebugOverlay:
    start_time: float = time.time()
    frame_count: int = 0
    fps: float = 0.0

    def update(self):
        self.frame_count += 1
        elapsed_time = time.time() - self.start_time
        if elapsed_time >= 1.0:
            self.fps = self.frame_count / elapsed_time
            self.start_time = time.time()
            self.frame_count = 0

    def render(self, window):
        # Render the debug overlay with FPS and other metrics
        window.clear()
        window.draw_text(f"FPS: {self.fps:.2f}", position=(10, 10), color=(1, 1, 1))
        # Additional debug information can be added here
        window.swap_buffers()