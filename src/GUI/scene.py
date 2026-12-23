from objects.light_sources.Base import LightSource
from core.ray import Ray
from objects.glass_shapes.Polygon import Polygon

class Scene:
    def __init__(self):
        self.__light_sources: list[LightSource] = []
        self.__glass_shapes: list[object] = []
        self.__refracted_light_rays: list[Ray] = []
        self.__last_glass_shape = None # get the last adjusted glass shape and light source
        self.__last_light_source = None # currently set to none as a default starting value
        self.termination_depth = 25
        self.grid_enabled = True # default value for grid being enabled
        self.adding_source = False # default value for adding source
        self.currently_adding_source = None # default value for currently adding source
        self.adding_glass_shape = False # default value for adding glass shape
        self.currently_adding_glass_shape = None # default value for currently adding glass shape
        self.__intermediate_polygon: Polygon = None # default value for intermediate polygon

    def add_light_source(self, light_source: LightSource):
        self.__light_sources.append(light_source)  # Add a light source to the scene

    def get_light_sources(self):
        return self.__light_sources # getter method

    def add_glass_shape(self, glass_shape: object):
        self.__glass_shapes.append(glass_shape)  # Add a glass shape to the scene

    def get_glass_shapes(self):
        return self.__glass_shapes  # getter method

    def handle_refractions(self):
        # handle all intersections with light rays and glass shapes in the scene
        for light_source in self.__light_sources:
            for ray in light_source.get_emitted_rays():
                for glass_shape in self.__glass_shapes:
                    self.__handle_intersection(ray, glass_shape)

    def __handle_intersection(self, ray: Ray, glass_shape: object):
        # check whether the light ray intersects with the glass shape
        pass

    def get_last_light_source(self) -> LightSource:
        return self.__last_light_source  # getter method for the last light source
    def get_last_glass_shape(self):
        return self.__last_glass_shape  # getter method for the last glass shape
    
    def get_intermediate_polygon(self) -> Polygon:
        return self.__intermediate_polygon  # getter method for the intermediate polygon

    def set_intermediate_polygon(self, polygon: Polygon):
        self.__intermediate_polygon = polygon  # setter method for the intermediate polygon

    def set_last_selected(self, last_selected_light_source, last_selected_glass_shape):
        self.__last_glass_shape = last_selected_glass_shape
        self.__last_light_source = last_selected_light_source