from GUI.renderer import Renderer
import ctypes
import os


if __name__ == "__main__":
    os.environ["SDL_RENDER_SCALE_QUALITY"] = "linear"
    # set scaling quality to linear for better graphics when scaling windows
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)  # per-monitor DPI aware
        # This makes it so that the window is scaled properly on high-DPI displays, 
        # and the mouse coordinates are accurate. Prevents fuzziness and bad graphics.
    except Exception:
        ctypes.windll.user32.SetProcessDPIAware() # incase the above fails
        # we have to fall back to the old method of doing it for old OSes, known as 
        # system DPI aware, which is not as good, but better than nothing.
    renderer = Renderer()
    renderer.run()