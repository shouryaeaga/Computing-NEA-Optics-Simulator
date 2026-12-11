import pygame

from GUI.scene import Scene
from GUI.simulator_ui import SimulatorUI
from objects.light_sources.Beam import Beam
from objects.light_sources.SingleRay import SingleRay
from objects.glass_shapes.Polygon import Polygon
from objects.glass_shapes.Rectangle import Rectangle

class InputHandler:
    __SELECTION_DISTANCE = 5

    def __init__(self, scene: Scene, simulation_ui: SimulatorUI):
        self.__scene = scene
        self.__dragged_object = None
        self.__dragged_point_index = None
        self.__simulator_ui = simulation_ui

    def handle_event(self, event: pygame.event.Event):
        # handle mouse events for selecting and dragging light sources and glass shapes
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.__start_drag(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.__stop_drag()
        elif event.type == pygame.MOUSEMOTION and self.__dragged_object is None:
            self.__update_hover_state(event.pos)

    def snap(self, position):
        # round to nearest 10 pixels if the grid is enabled
        if self.__scene.grid_enabled:
            return (round(position[0] / 10) * 10, round(position[1] / 10) * 10)
        return position

    def update(self, mouse_position):
        mouse_position = self.snap(mouse_position) # snap the mouse position to the grid if enabled
        # update and drag the selected object if there is one
        if self.__dragged_object is not None:
            self.__update_dragged_object(mouse_position)
            return True
        return False

    def __start_drag(self, mouse_position):
        mouse_position = self.snap(mouse_position) # snap the mouse position to the grid if enabled
        # check all light sources
        for light_source in self.__scene.get_light_sources():
            # loop through all the points
            for point_index, point in enumerate(
                light_source.get_selectable_points()
            ):
                # check if that point is near the light source and if so set it to be selected
                if self.__is_near_point(mouse_position, point):
                    self.__dragged_object = light_source
                    self.__dragged_point_index = point_index
                    light_source.set_selected(True)
                    self.__scene.set_last_selected(light_source, None)
                    self.__simulator_ui.update_last_selected(light_source, None)
                    self.__simulator_ui.update_light_source_sliders(light_source.get_wavelength(), light_source.get_intensity())
                    # set the last adjusted light source to be the one that is being dragged
                    return

        for glass_shape in self.__scene.get_glass_shapes():
            # loop through all the vertices of the glass shape
            for point_index, point in enumerate(
                glass_shape.get_vertices()
            ):
                # if nearby, then set glass shape to be selected
                if self.__is_near_point(mouse_position, point):
                    self.__dragged_object = glass_shape
                    self.__dragged_point_index = point_index
                    glass_shape.set_selected(True)
                    self.__scene.set_last_selected(None, glass_shape)
                    self.__simulator_ui.update_last_selected(None, glass_shape)
                    # set the last adjusted glass shape to be the one that is being dragged
                    return

        # if the mouse is within the ui's bounds, dont change anything
        bounding_boxes = self.__simulator_ui.lightsource_container.get_relative_rect(), self.__simulator_ui.glassshape_container.get_relative_rect(),
        for bounding_box in bounding_boxes:
            if bounding_box.collidepoint(mouse_position):
                return

        self.__scene.set_last_selected(None, None) # if nothing is selected then deselect everything
        self.__simulator_ui.update_last_selected(None, None) # update the last selected labels to show that nothing is selected

    def __stop_drag(self):
        self.__dragged_object = None
        self.__dragged_point_index = None

    def __update_hover_state(self, mouse_position):
        mouse_position = self.snap(mouse_position) # snap the mouse position to the grid if enabled
        for light_source in self.__scene.get_light_sources():
            # check whether the mouse is near any of the light source's selectable points
            light_source.set_selected(any(
                self.__is_near_point(mouse_position, point)
                for point in light_source.get_selectable_points()
            ))
        for glass_shape in self.__scene.get_glass_shapes():
            # check whether the mouse is near any of the glass shape's vertices
            glass_shape.set_selected(any(
                self.__is_near_point(mouse_position, point)
                for point in glass_shape.get_vertices()
            ))

    # Updates the positions of the dragged object based on the mouse position
    def __update_dragged_object(self, mouse_position):
        mouse_position = self.snap(mouse_position) # snap the mouse position to the grid if enabled
        dragged_object = self.__dragged_object
        point_index = self.__dragged_point_index
        if issubclass(type(dragged_object), Rectangle):
            dragged_object.update_size(mouse_position, ["tl", "tr", "br", "bl"][point_index])
            return

        if isinstance(dragged_object, Beam):
            endpoints = list(dragged_object.get_endpoints())
            endpoints[point_index] = mouse_position
            dragged_object.update_points(*endpoints)
        elif isinstance(dragged_object, SingleRay) and point_index == 1:
            dragged_object.update_direction(mouse_position)
        elif isinstance(dragged_object, SingleRay):
            dragged_object.update_position(mouse_position)
            dragged_object.update_direction(
                dragged_object.get_selectable_points()[1]
            )
        else:
            dragged_object.update_position(mouse_position)

    def __is_near_point(self, first_point, second_point):
        return (
            abs(first_point[0] - second_point[0]) < self.__SELECTION_DISTANCE
            and abs(first_point[1] - second_point[1]) < self.__SELECTION_DISTANCE
        )
    
