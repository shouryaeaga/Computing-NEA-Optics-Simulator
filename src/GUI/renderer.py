import pygame, pygame_gui

from GUI.glass_shape_renderer import GlassShapeRenderer
from GUI.input_handler import InputHandler
from GUI.scene import Scene
from GUI.light_source_renderer import LightSourceRenderer
from objects.glass_shapes.Rectangle import Rectangle
from objects.light_sources.Beam import Beam
from objects.light_sources.PointSource import PointSource
from GUI.refraction_engine import RefractionEngine
from objects.light_sources.SingleRay import SingleRay
from GUI.simulator_ui import SimulatorUI


class Renderer:
    __LOGICAL_WINDOW_SIZE = (1280, 720)
    __BACKGROUND_COLOUR = (34, 34, 34)
    # use a super sampling factor for the light rays to get rid of Moire patterns
    __SUPER_SAMPLING_FACTOR = 2
    __GRID_SIZE = 10 # grid size in pixels for each length of the square.


    def __init__(self):
        pygame.init()
        self.__screen = pygame.display.set_mode(
            self.__LOGICAL_WINDOW_SIZE,
            pygame.SCALED | pygame.RESIZABLE
        )
        self.__transparent_surface = pygame.Surface(self.__LOGICAL_WINDOW_SIZE, pygame.SRCALPHA)
        self.__transparent_surface.fill((0, 0, 0, 0))  # Fill with transparent color

        self.__font = pygame.font.SysFont("Arial", 18)


        self.__transparent_ray_surface = pygame.Surface(
            (self.__LOGICAL_WINDOW_SIZE[0] * self.__SUPER_SAMPLING_FACTOR, self.__LOGICAL_WINDOW_SIZE[1] * self.__SUPER_SAMPLING_FACTOR),
            pygame.SRCALPHA
        )
        pygame.display.set_caption("Optics Simulator")
        self.__clock = pygame.time.Clock()

        self.__scene = Scene()
        self.__scene_ui = SimulatorUI(self.__LOGICAL_WINDOW_SIZE, self.__scene)
        self.__input_handler = InputHandler(self.__scene, self.__scene_ui)
        self.__light_source_renderer = LightSourceRenderer(self.__screen, self.__transparent_ray_surface, self.__scene, self.__SUPER_SAMPLING_FACTOR)
        self.__glass_shape_renderer = GlassShapeRenderer(self.__screen, self.__transparent_surface)
        self.__refraction_engine = RefractionEngine(self.__scene)
        self.__scene_changed = True

        # make two single light rays shooting in some angle at the rectangle from the exact same point, but very different wavelengths
        test_ray1 = SingleRay((100, 100), (200, 200), wavelength=600, intensity=1.0)
        test_ray2 = SingleRay((100, 100), (200,200), wavelength=700, intensity=1.0)
        self.__scene.add_light_source(test_ray1)
        self.__scene.add_light_source(test_ray2)
        test_point_source = PointSource((100, 100), wavelength=600, intensity=1.0)
        self.__scene.add_light_source(test_point_source)

        glass_a = Rectangle(150, 300, (250, 150), refractive_index=2.0)
        self.__scene.add_glass_shape(glass_a)

    def run(self):
        self.__refraction_engine.refracted_rays.clear()
        self.__refraction_engine.calculate_refractions()
        while True:
            self.__handle_events()
            self.__render()
            


    def __handle_events(self):
        dt = self.__clock.tick(200) / 1000.0  # Limit to 60 frames per second and get delta time in seconds
        scene_changed = False
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            # handle events from the input handler
            self.__input_handler.handle_event(event)
            _, ui_scene_changed = self.__scene_ui.process_event(event) # handle scene ui events
            scene_changed = ui_scene_changed or scene_changed
            
        # update the scene ui
        self.__scene_ui.update(dt)

        scene_changed = self.__input_handler.update(pygame.mouse.get_pos()) or scene_changed
        if scene_changed:
            # check if the scene has changed, then we need to calculate the refractions again
            self.__refraction_engine.refracted_rays.clear()
            self.__refraction_engine.calculate_refractions()
            self.__scene_changed = True
        

    def __render(self):
        self.__screen.fill(self.__BACKGROUND_COLOUR)
        self.__transparent_surface.fill((0, 0, 0, 0))  # Clear the transparent surface
        # need to render the glass shapes before the light rays so that the rays appear on top of the glass shapes
        # draw the grid as early as possible so that it is behind everything else
        if self.__scene.grid_enabled:
            for x in range(self.__GRID_SIZE, self.__LOGICAL_WINDOW_SIZE[0], self.__GRID_SIZE): # loop through the width of the window
                pygame.draw.aaline(self.__transparent_surface, (50, 50, 50), (x, 0), (x, self.__LOGICAL_WINDOW_SIZE[1]), 1)
                # draw some anti aliased lines for the grid so that it looks not pixelated
            for y in range(self.__GRID_SIZE, self.__LOGICAL_WINDOW_SIZE[1], self.__GRID_SIZE): # loop through the height of the window
                pygame.draw.aaline(self.__transparent_surface, (50, 50, 50), (0, y), (self.__LOGICAL_WINDOW_SIZE[0], y), 1)
                # we use a grayish colour so that it is not too distracting and can be seen behind the glass shapes and light rays.

        self.__glass_shape_renderer.render(
            self.__scene.get_glass_shapes()
        )
        self.__light_source_renderer.render(
            self.__scene.get_light_sources(),
            self.__refraction_engine.refracted_rays,
            scene_changed=self.__scene_changed
        )
        self.__scene_changed = False  # Reset the scene changed flag after rendering

        self.__screen.blit(self.__transparent_surface, (0, 0))
        self.__screen.blit(pygame.transform.smoothscale(self.__transparent_ray_surface, self.__LOGICAL_WINDOW_SIZE), (0, 0))


        self.__scene_ui.draw(self.__screen)  # Draw the UI elements on the main screen

        # write text on the screen for fps in top left corner small
        fps_text = self.__font.render(f"FPS: {int(self.__clock.get_fps())}", True, (255, 255, 255))
        self.__screen.blit(fps_text, (10, 10))

        pygame.display.flip()
