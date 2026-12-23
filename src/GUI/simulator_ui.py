import pygame, pygame_gui
from pygame_gui.elements import UIButton, UILabel, UIWindow, UIHorizontalSlider, UITextEntryLine, UIPanel, UIDropDownMenu, UICheckBox
from GUI.scene import Scene
# from GUI.input_handler import InputHandler

class SimulatorUI:
    def __init__(self, window_size, scene: Scene):
        self.__manager = pygame_gui.UIManager(window_size)
        self.__manager.get_theme().load_theme('./src/GUI/ui_theme.json')
        self.__scene = scene
        self.__intermediate_polygon = False
        # self.__input_handler = input_handler
        
        ### LIGHT SOURCE CONFIGURATION PANEL STUFF BELOW

        self.lightsource_container = UIWindow( # create a new light source control window
            pygame.rect.Rect(10, 10, 300, 400),
            self.__manager,
            "Light Source Controls"
        )

        # add sliders for wavelength and intensity
        self.__lightsource_wavelength = UIHorizontalSlider(
            pygame.rect.Rect(10, 50, 280, 30),
            500,
            (380, 780),
            self.__manager,
            container=self.lightsource_container
        )
        self.__lightsource_intensity = UIHorizontalSlider(
            pygame.rect.Rect(10, 100, 280, 30),
            1.0,
            (0.0, 1.0),
            self.__manager,
            container=self.lightsource_container
        )

        # add labels for sliders
        self.__lightsource_wavelength_label = UILabel(
            pygame.rect.Rect(10, 20, 280, 20),
            "Wavelength (nm):",
            self.__manager,
            container=self.lightsource_container
        )
        self.__lightsource_intensity_label = UILabel(
            pygame.rect.Rect(10, 80, 280, 20),
            "Intensity:",
            self.__manager,
            container=self.lightsource_container
        )

        self.__last_lightsource_selected = UILabel(
            pygame.rect.Rect(10, 140, 280, 20),
            "No light source selected",
            self.__manager,
            container=self.lightsource_container,
            visible=True
        )

        ### GLASS SHAPE CONFIGURATION PANEL STUFF BELOW

        self.glassshape_container = UIWindow( # create a new glass shape control window
            pygame.rect.Rect(10, 420, 300, 400),
            self.__manager,
            "Glass Shape Controls"
        )
        self.glassshape_container.set_position((10, 420))  # Set the position of the glass shape container
        self.__glass_refractive_index_input = UITextEntryLine(
            pygame.rect.Rect(10, 50, 280, 30),
            self.__manager,
            container=self.glassshape_container,
        )
        # set allowed characters to only decimals for defensive design
        self.__glass_refractive_index_input.set_allowed_characters(["0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "."])
        self.__glass_refractive_index_label = UILabel(
            pygame.rect.Rect(10, 20, 280, 20),
            "Refractive Index:",
            self.__manager,
            container=self.glassshape_container
        )
        self.__last_glassshape_selected = UILabel(
            pygame.rect.Rect(10, 90, 280, 20),
            "No glass shape selected",
            self.__manager,
            container=self.glassshape_container,
            visible=True
        )
        self.__error_glassshape_label = UILabel(
            pygame.rect.Rect(10, 120, 280, 20),
            "Erroneous refractive index entered",
            self.__manager,
            container=self.glassshape_container,
            visible=False
        )
        self.__intermediate_polygon_button = UIButton(
            pygame.rect.Rect(10, 150, 280, 30),
            "Finish Intermediate Polygon",
            self.__manager,
            container=self.glassshape_container,
            visible=False
        ) # this button will be used to finish the intermediate polygon when adding a custom glass shape.

        ### NAVBAR AT TOP UI ELEMENTS
        self.navbar = UIPanel( # a navbar is just basically a panel that stretches all the way across the screen
            pygame.rect.Rect(0, 0, window_size[0], 50),
            starting_height=1,
            manager=self.__manager,
            container=None,
        )

        self.light_sources_dropdown = UIDropDownMenu(
            options_list=["Select Light Source", "Point Source", "Beam", "Single Ray"],
            starting_option="Select Light Source",
            relative_rect=pygame.rect.Rect(10, 10, 200, 30),
            manager=self.__manager,
            # get rid of container so that it is not in the navbar panel.
        )

        self.glass_shapes_dropdown = UIDropDownMenu(
            options_list=["Select Glass Shape", "Rectangle", "Custom"],
            starting_option="Select Glass Shape",
            relative_rect=pygame.rect.Rect(220, 10, 200, 30),
            manager=self.__manager
        )

        self.__import_button = UIButton( # import and export scene buttons
            relative_rect=pygame.rect.Rect(430, 10, 100, 30),
            text="Import",
            manager=self.__manager
        )
        self.__export_button = UIButton(
            relative_rect=pygame.rect.Rect(540, 10, 100, 30),
            text="Export",
            manager=self.__manager
        )
        self.__terminate_rays_label = UILabel( # label that shows that the termination depth is set to the value in the placeholder next to it
            relative_rect=pygame.rect.Rect(650, 10, 150, 30),
            text="Termination depth:",
            manager=self.__manager
        )
        self.__terminate_rays_number = UITextEntryLine(
            relative_rect=pygame.rect.Rect(800, 10, 100, 30),
            manager=self.__manager,
            initial_text=str(self.__scene.termination_depth)
        )

        self.__terminate_rays_number.set_allowed_characters('numbers') # defensive design to only allow numbers to be entered.
        
        self.__grid_checkbox = UICheckBox( # checkbox to toggle the grid functionality on and off.
            relative_rect=pygame.rect.Rect(910, 10, 30, 30),
            text="Show Grid",
            manager=self.__manager,
            initial_state=self.__scene.grid_enabled
        )

    def process_event(self, event):
        # need to handle the event in the ui manager first
        handled = self.__manager.process_events(event)
        source_changed = False

        # check if the event is a change for the grid
        if event.type == pygame_gui.UI_CHECK_BOX_CHECKED or event.type == pygame_gui.UI_CHECK_BOX_UNCHECKED: # check if the state of the checkbox has changed
            if event.ui_element == self.__grid_checkbox: # ensure it is the correct checkbox that has been changed
                self.__scene.grid_enabled = self.__grid_checkbox.is_checked # update the scene's grid enabled state to match the checkbox state

        # light source wavelength and intensity slider event
        if event.type == pygame_gui.UI_HORIZONTAL_SLIDER_MOVED:
            if event.ui_element == self.__lightsource_wavelength:
                last_light_source = self.__scene.get_last_light_source()
                if last_light_source is not None:
                    last_light_source.set_wavelength(event.value) # update the wavelength of the last light source.
                    source_changed = True
            if event.ui_element == self.__lightsource_intensity:
                last_light_source = self.__scene.get_last_light_source()
                if last_light_source is not None:
                    last_light_source.set_intensity(event.value) # update the intensity of the last light source.
                    source_changed = True

        # update the refractive index
        if event.type == pygame_gui.UI_TEXT_ENTRY_FINISHED:
            if event.ui_element == self.__glass_refractive_index_input:
                last_glass_shape = self.__scene.get_last_glass_shape()
                if last_glass_shape is not None:
                    try:
                        new_refractive_index = float(self.__glass_refractive_index_input.get_text()) 
                        # get the new refractive index
                        if new_refractive_index <= 0:
                            raise ValueError
                        last_glass_shape.set_refractive_index(new_refractive_index)
                        source_changed = True
                        self.__error_glassshape_label.visible = False # hide the error label if the input is valid
                    except ValueError:
                        # Handle the case where the input is not a valid float
                        self.__error_glassshape_label.visible = True

        if event.type == pygame_gui.UI_DROP_DOWN_MENU_CHANGED:
            # this event checks for when a drop down has changed
            if event.ui_element == self.light_sources_dropdown:
                # self.__input_handler.current_light_source_points = [] # reset the current light source points to an empty list when a new light source is selected
                selected_option = event.text
                if selected_option != "Select Light Source":
                    self.__scene.adding_source = True
                    self.__scene.currently_adding_source = selected_option
                    # this means we want to add a new light source to the scene
                else:
                    self.__scene.adding_source = False
                    self.__scene.currently_adding_source = None
                    # we arent adding any light sources so this is just normal behaviour
            elif event.ui_element == self.glass_shapes_dropdown:
                # self.__input_handler.current_glass_shape_points = [] # reset the current glass shape points to an empty list when a new glass shape is selected
                selected_option = event.text
                if selected_option != "Select Glass Shape":
                    self.__scene.adding_glass_shape = True
                    self.__scene.currently_adding_glass_shape = selected_option
                    # this means we want to add a new glass shape to the scene
                else:
                    self.__scene.adding_glass_shape = False
                    self.__scene.currently_adding_glass_shape = None
                    # we arent adding any glass shapes so this is just normal behaviour
        
        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            if event.ui_element == self.__intermediate_polygon_button:
                # we want to finish the intermediate polygon and add it to the scene as a glass shape
                intermediate_polygon = self.__scene.get_intermediate_polygon()
                if intermediate_polygon is not None:
                    self.__scene.add_glass_shape(intermediate_polygon)
                    self.__scene.set_intermediate_polygon(None) # reset the intermediate polygon in the scene to None
                    self.set_intermediate_polygon_state(False) # reset the intermediate polygon state in the ui to False

        
        return handled, source_changed



    def update(self, dt):
        # update the ui manager
        self.__manager.update(dt)

    def draw(self, surface):
        # draw out the ui
        self.__manager.draw_ui(surface)

    def update_last_selected(self, last_selected_light_source, last_selected_glass_shape):
        # update the last selected light source and glass shape labels
        if last_selected_light_source is not None:
            self.__last_lightsource_selected.visible = False
        else:
            self.__last_lightsource_selected.visible = True

        if last_selected_glass_shape is not None:
            self.__last_glassshape_selected.visible = False
        else:
            self.__last_glassshape_selected.visible = True

    def update_light_source_sliders(self, wavelength, intensity):
        # update the light source sliders to match the selected light source's properties
        self.__lightsource_wavelength.set_current_value(wavelength)
        self.__lightsource_intensity.set_current_value(intensity)

    def set_intermediate_polygon_state(self, intermediate_polygon):
        self.__intermediate_polygon = intermediate_polygon
        if self.__intermediate_polygon:
            self.__intermediate_polygon_button.show()
        else:
            self.__intermediate_polygon_button.hide()