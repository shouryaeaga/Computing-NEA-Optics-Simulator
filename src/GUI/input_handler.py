import pygame

from GUI.scene import Scene
from GUI.simulator_ui import SimulatorUI
from objects.light_sources.Beam import Beam
from objects.light_sources.SingleRay import SingleRay
from objects.light_sources.PointSource import PointSource
from objects.glass_shapes.Polygon import Polygon
from objects.glass_shapes.Rectangle import Rectangle

class InputHandler:
    __SELECTION_DISTANCE = 10

    def __init__(self, scene: Scene, simulation_ui: SimulatorUI):
        self.__scene = scene
        self.__dragged_object = None
        self.__dragged_point_index = None
        self.__simulator_ui = simulation_ui
        self.current_light_source_points = [] # store the points of the light source being added
        self.current_glass_shape_points = [] # store the points of the glass shape being added

    def handle_event(self, event: pygame.event.Event):
        # handle mouse events for adding light sources
        if self.__scene.adding_source and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # if the mouse is within the ui's bounds, dont change anything
            mouse_position = event.pos
            bounding_boxes = self.__simulator_ui.lightsource_container.get_relative_rect(), self.__simulator_ui.glassshape_container.get_relative_rect(), self.__simulator_ui.navbar.get_relative_rect()
            for bounding_box in bounding_boxes:
                if bounding_box.collidepoint(mouse_position):
                    self.__scene.currently_adding_source = None # reset the currently adding source to none if the mouse is within the ui's bounds
                    self.__scene.adding_source = False # reset the adding source to false if the mouse is within the ui's bounds
                    self.current_light_source_points.clear() # clear the current light source points
                    return False
            mouse_position = self.snap(event.pos) # need to snap the mouse to the grid if enabled
            if self.__scene.currently_adding_source == "Single Ray":
                # create a single ray light source
                if len(self.current_light_source_points) == 0:
                    self.current_light_source_points.append(mouse_position) # create the first point of the single ray light source
                elif len(self.current_light_source_points) == 1:
                    self.current_light_source_points.append(mouse_position) # now we have all the points needed
                    new_single_ray = SingleRay(
                        position=self.current_light_source_points[0],
                        direction_point=self.current_light_source_points[1],
                        wavelength=500, # default wavelength to 500nm
                        intensity=1.0 # default intensity to 1.0
                    ) # create the single ray and then just add it to the scene
                    self.__scene.add_light_source(new_single_ray)
                    self.current_light_source_points.clear() # reset everything for the next light source
            elif self.__scene.currently_adding_source == "Beam":
                # create a beam light source
                if len(self.current_light_source_points) == 0:
                    self.current_light_source_points.append(mouse_position) # create the first point of the beam light source
                elif len(self.current_light_source_points) == 1:
                    self.current_light_source_points.append(mouse_position) # now we have all the points needed
                    new_beam = Beam(
                        point_one=self.current_light_source_points[0],
                        point_two=self.current_light_source_points[1],
                        wavelength=500, # default wavelength to 500nm
                        intensity=1.0, # default intensity to 1.0,
                        ray_spacing=5 # default ray spacing to 5 pixels
                    ) # create the beam and then just add it to the scene
                    self.__scene.add_light_source(new_beam)
                    self.current_light_source_points.clear() # reset everything for the next light source
            elif self.__scene.currently_adding_source == "Point Source":
                # create a point light source
                new_point_light_source = PointSource(
                    position=mouse_position,
                    wavelength=500, # default wavelength to 500nm
                    intensity=1.0 # default intensity to 1.0
                ) # create the point light source and then just add it to the scene
                self.__scene.add_light_source(new_point_light_source)
            return True

        if self.__scene.adding_glass_shape and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # if the mouse is within the ui's bounds, dont change anything
            mouse_position = event.pos
            bounding_boxes = self.__simulator_ui.lightsource_container.get_relative_rect(), self.__simulator_ui.glassshape_container.get_relative_rect(), self.__simulator_ui.navbar.get_relative_rect()
            for bounding_box in bounding_boxes:
                if bounding_box.collidepoint(mouse_position):
                    return False
            mouse_position = self.snap(event.pos) # need to snap the mouse to the grid if enabled
            if self.__scene.currently_adding_glass_shape == "Rectangle":
                # create a rectangle glass shape
                if len(self.current_glass_shape_points) == 0:
                    self.current_glass_shape_points.append(mouse_position) # create the first point of the rectangle glass shape
                elif len(self.current_glass_shape_points) == 1:
                    self.current_glass_shape_points.append(mouse_position) # now we have all the points needed
                    # we need to figure out the points that these correspond to for the rectangle
                    if self.current_glass_shape_points[0][0] < self.current_glass_shape_points[1][0]:
                        if self.current_glass_shape_points[0][1] < self.current_glass_shape_points[1][1]:
                            top_left = self.current_glass_shape_points[0]
                            bottom_right = self.current_glass_shape_points[1]
                        else:
                            top_left = (self.current_glass_shape_points[0][0], self.current_glass_shape_points[1][1])
                            bottom_right = (self.current_glass_shape_points[1][0], self.current_glass_shape_points[0][1])
                    else:
                        if self.current_glass_shape_points[0][1] < self.current_glass_shape_points[1][1]:
                            top_left = (self.current_glass_shape_points[1][0], self.current_glass_shape_points[0][1])
                            bottom_right = (self.current_glass_shape_points[0][0], self.current_glass_shape_points[1][1])
                        else:
                            top_left = (self.current_glass_shape_points[1][0], self.current_glass_shape_points[1][1])
                            bottom_right = (self.current_glass_shape_points[0][0], self.current_glass_shape_points[0][1])
                    # the above is just a bunch of logic to figure out what the top left and bottom right points are
                    # cause like if the user drags from bottom right to top left, then the first point will be bottom right
                    # and this needs to be accounted for obv
                    new_rectangle = Rectangle(
                        width=bottom_right[0] - top_left[0],
                        height=bottom_right[1] - top_left[1],
                        position=top_left,
                        refractive_index=1.5 # default refractive index to 1.5
                    ) # create the rectangle and then just add it to the scene
                    self.__scene.add_glass_shape(new_rectangle)
                    self.current_glass_shape_points.clear() # reset everything for the next glass shape
            elif self.__scene.currently_adding_glass_shape == "Custom":
                # create a polygon glass shape
                self.current_glass_shape_points.append(mouse_position) # add the point to the list of points for the polygon
                if len(self.current_glass_shape_points) >= 3:
                    # render a intermediate polygon to show the user what the polygon will look like
                    intermediate_polygon = Polygon(
                        position=self.current_glass_shape_points[0],
                        vertices=self.current_glass_shape_points.copy(),
                        refractive_index=1.5 # default refractive index to 1.5
                    )
                    self.__scene.set_intermediate_polygon(intermediate_polygon)
                    self.__simulator_ui.set_intermediate_polygon_state(True)
                    
                    
            return True # say that the scene has changed


        # handle mouse events for selecting and dragging light sources and glass shapes
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.__start_drag(event.pos)
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.__stop_drag()
        elif event.type == pygame.MOUSEMOTION and self.__dragged_object is None:
            self.__update_hover_state(event.pos)

        return False

    def snap(self, position):
        # round to nearest 10 pixels if the grid is enabled
        if self.__scene.grid_enabled:
            return (round(position[0] / 10) * 10, round(position[1] / 10) * 10)
        return position

    def update(self, mouse_position):
        mouse_position = self.snap(mouse_position) # snap the mouse position to the grid if enabled
        # update and drag the selected object if there is one
        if self.__dragged_object is not None and not self.__scene.adding_source:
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
        if issubclass(type(dragged_object), Polygon):
            vertices = dragged_object.get_vertices()
            vertices[point_index] = mouse_position
            dragged_object.set_vertices(vertices)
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
    
