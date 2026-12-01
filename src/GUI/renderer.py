import pygame

from GUI.glass_shape_renderer import GlassShapeRenderer
from GUI.input_handler import InputHandler
from GUI.scene import Scene
from GUI.light_source_renderer import LightSourceRenderer
from objects.glass_shapes.Rectangle import Rectangle
from objects.light_sources.Beam import Beam
from objects.light_sources.PointSource import PointSource
from GUI.refraction_engine import RefractionEngine
from objects.light_sources.SingleRay import SingleRay


class Renderer:
    __WINDOW_SIZE = (1200, 700)
    __BACKGROUND_COLOUR = (34, 34, 34)
    # use a super sampling factor for the light rays to get rid of Moire patterns
    __SUPER_SAMPLING_FACTOR = 4

    def __init__(self):
        pygame.init()
        self.__screen = pygame.display.set_mode(
            self.__WINDOW_SIZE,
        )
        self.__transparent_surface = pygame.Surface(self.__WINDOW_SIZE, pygame.SRCALPHA)
        self.__transparent_surface.fill((0, 0, 0, 0))  # Fill with transparent color

        self.__transparent_ray_surface = pygame.Surface(
            (self.__WINDOW_SIZE[0] * self.__SUPER_SAMPLING_FACTOR, self.__WINDOW_SIZE[1] * self.__SUPER_SAMPLING_FACTOR),
            pygame.SRCALPHA
        )
        pygame.display.set_caption("Optics Simulator")
        self.__clock = pygame.time.Clock()

        self.__scene = Scene()
        self.__input_handler = InputHandler(self.__scene)
        self.__light_source_renderer = LightSourceRenderer(self.__screen, self.__transparent_ray_surface, self.__scene)
        self.__glass_shape_renderer = GlassShapeRenderer(self.__screen, self.__transparent_surface)
        self.__refraction_engine = RefractionEngine(self.__scene)
        self.__scene_changed = True

        # make two single light rays shooting in some angle at the rectangle from the exact same point, but very different wavelengths
        test_ray1 = SingleRay((100, 100), (200, 200), wavelength=400, intensity=1.0)
        test_ray2 = SingleRay((100, 100), (200,200), wavelength=700, intensity=1.0)
        self.__scene.add_light_source(test_ray1)
        self.__scene.add_light_source(test_ray2)

        glass_a = Rectangle(150, 300, (250, 150), refractive_index=2.0)
        self.__scene.add_glass_shape(glass_a)

    def run(self):
        self.__refraction_engine.refracted_rays.clear()
        self.__refraction_engine.calculate_refractions()
        while True:
            self.__handle_events()
            self.__render()
            self.__clock.tick(165)  # Limit to 60 frames per second
            


    def __handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            self.__input_handler.handle_event(event)

        scene_changed = self.__input_handler.update(pygame.mouse.get_pos())
        if scene_changed:
            self.__refraction_engine.refracted_rays.clear()
            self.__refraction_engine.calculate_refractions()
            self.__scene_changed = True
        

    def __render(self):
        self.__screen.fill(self.__BACKGROUND_COLOUR)
        self.__transparent_surface.fill((0, 0, 0, 0))  # Clear the transparent surface
        # need to render the glass shapes before the light rays so that the rays appear on top of the glass shapes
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
        self.__screen.blit(pygame.transform.smoothscale(self.__transparent_ray_surface, self.__WINDOW_SIZE), (0, 0))

        # write text on the screen for fps in top left corner small
        font = pygame.font.SysFont("Arial", 18)
        fps_text = font.render(f"FPS: {int(self.__clock.get_fps())}", True, (255, 255, 255))
        self.__screen.blit(fps_text, (10, 10))
        pygame.display.flip()
