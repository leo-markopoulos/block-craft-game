import pyglet
from engine.app import GameApp


def main():
    config = pyglet.gl.Config(
        double_buffer=True,
        depth_size=24,
        major_version=3,
        minor_version=3,
        forward_compatible=True,
    )
    window = pyglet.window.Window(
        width=1024,
        height=768,
        caption="Voxel Sandbox",
        resizable=True,
        config=config,
    )
    GameApp(window)
    pyglet.app.run()


if __name__ == "__main__":
    main()
