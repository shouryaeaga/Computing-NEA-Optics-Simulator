import numpy as np

from core.ray import Ray
from GUI.scene import Scene
from objects.glass_shapes.Polygon import Polygon
from core.optics_maths import snells_law, fresnel_reflectance, reflection_vector, cauchy_equation
from collections import deque

AIR_REFRACTIVE_INDEX = 1.0
MIN_RAY_INTENSITY = 0.01

class RefractionEngine:
    def __init__(self, scene: Scene):
        self.__scene = scene
        self.refracted_rays: list[Ray] = []  # Store the refracted rays in the scene

    def calculate_refractions(self):
        queue = deque()
        for light_source in self.__scene.get_light_sources():
            queue.extend(light_source.get_emitted_rays())

        while queue:
            # get the next ray from the queue
            ray = queue.popleft()
            self.refracted_rays.append(ray)  # every ray is stored exactly once
            if ray.get_intensity() < MIN_RAY_INTENSITY:
                continue

            # we only want to refract rays that have not reached the maximum depth
            if ray.get_depth() >= self.__scene.termination_depth:
                continue

            refracted_ray, reflected_ray, point = self.__get_refracted_ray(ray)
            if refracted_ray is None:  # ray escaped the scene, leave it at its default length
                if reflected_ray is not None:
                    ray.set_distance(np.linalg.norm(np.array(point) - np.array(ray.get_start_point())))
                    queue.append(reflected_ray)
                else:
                    ray.set_distance(1500)
                continue

            # make this ray end at the intersection point, so it does not continue.
            start = np.array(ray.get_start_point(), dtype=float)
            ray.set_distance(np.linalg.norm(np.array(point) - start))
            if refracted_ray is not None:
                queue.append(refracted_ray)
            if reflected_ray is not None:
                queue.append(reflected_ray)

    def __get_refracted_ray(self, ray: Ray):
        # we need to find the closest intersection point
        point, glass_shape, edge = self.__find_closest_intersection(ray)
        if point is not None and glass_shape is not None:
            # refracted ray must now be calculated based on the intersection point and the normal of the glass shape's edge at that point
            edge_start, edge_end = edge
            edge_vector = np.array(edge_end) - np.array(edge_start)
            # normal vector must be perpendicular to the edge vector
            # it must also be point towards where the ray came from, as that is how the utility libraries work.
            normal_vector = np.array([-edge_vector[1], edge_vector[0]], dtype=float)
            normal_vector /= np.linalg.norm(normal_vector)
            # check if the normal vector is pointing towards the ray's start point, if not,
            # then we need to flip the normal vector
            # Flip it when it points in the same direction as the ray.
            if np.dot(normal_vector, np.array(ray.get_direction())) > 0:
                normal_vector = -normal_vector
            # Use the current medium to determine whether this is an entry or exit.
            n1 = ray.get_refractive_index()
            glass_index = glass_shape.get_refractive_index()
            # we need to adjust for the cauchy equation
            if np.isclose(n1, glass_index):
                # The ray may be leaving this shape, or entering a neighbouring
                # shape with the same index. 
                # SO we can looka t a point a tiny bit ahead to see if it is inside a glass shape or nah.
                probe_point = np.array(point) + np.array(ray.get_direction()) * 1e-6
                n2 = self.__get_refractive_index_at_point(probe_point)
                if n2 == AIR_REFRACTIVE_INDEX:
                    # ray is leaving the glass shape, so we would need to adjust the refractive index of the first medium
                    adjusted_glass_index = cauchy_equation(glass_index, 0.04, ray.get_wavelength()*10**-3) # wavelength sohuld be in micrometers
                    n1 = adjusted_glass_index
            else:
                # we need to now adjust the refractive index
                adjusted_glass_index = cauchy_equation(glass_index, 0.04, ray.get_wavelength()*10**-3) # wavelength sohuld be in micrometers 
                # cause that was what was in the analysis thingy.
                n2 = adjusted_glass_index

            new_direction = snells_law(
                n1, n2, np.array(ray.get_direction(), dtype=float), normal_vector
            )
            # Total internal reflection does not change the ray's medium.
            cos_theta_i = -np.dot(normal_vector, ray.get_direction())
            square_root_term = 1 - (n1 / n2) ** 2 * (1 - cos_theta_i**2)
            next_refractive_index = n1 if square_root_term < 0 else n2
            # the new ray must start at intersection point but a little further, so it does not bug out
            # as refraction point will be on the edge and so it will intersect and think it is still in the glass shape

            next_start = np.array(point) + new_direction * 1e-6

            reflected_ray = None
            current_ray_intensity = ray.get_intensity()
            transmitted_intensity = current_ray_intensity

            reflected_vector = reflection_vector(
                np.array(ray.get_direction(), dtype=float),
                normal_vector,
            )

            if square_root_term < 0:
                # Total internal reflection: all remaining intensity reflects.
                reflected_ray = Ray(
                    np.array(point) + reflected_vector * 1e-6,
                    reflected_vector,
                    ray.get_wavelength(),
                    current_ray_intensity,
                    ray.get_depth() + 1,
                    n1,
                )
                refracted_ray = None
                return refracted_ray, reflected_ray, point

            # Calculate partial reflection using the Fresnel equations.
            if square_root_term >= 0:
                angle_of_incidence = np.arccos(cos_theta_i)
                reflected_intensity = fresnel_reflectance(n1, n2, angle_of_incidence)
                reflected_ray = Ray(
                    np.array(point) + reflected_vector * 1e-6,
                    reflected_vector,
                    ray.get_wavelength(),
                    reflected_intensity*current_ray_intensity,
                    ray.get_depth() + 1,
                    n1,  # reflected ray stays in the same medium
                )
                transmitted_intensity = current_ray_intensity - reflected_intensity*current_ray_intensity
                
            refracted_ray = Ray(
                next_start,
                new_direction,
                ray.get_wavelength(),
                transmitted_intensity,
                ray.get_depth() + 1,
                next_refractive_index,
            )
            
            return refracted_ray, reflected_ray, point
        return None, None, None  # no intersection point found, so the ray escapes the scene

    def __get_refractive_index_at_point(self, point):
        # Return the index of the glass containing this point. If no polygon
        # contains it, the point is in the surrounding air.
        for glass_shape in self.__scene.get_glass_shapes():
            if isinstance(glass_shape, Polygon) and self.__point_is_inside_polygon(point, glass_shape):
                return glass_shape.get_refractive_index()
        return AIR_REFRACTIVE_INDEX

    def __point_is_inside_polygon(self, point, polygon):
        # Cast an imaginary horizontal ray from the point to the right. Every
        # time it crosses a polygon edge, toggle the inside/outside state.
        # THis works since if the point is inside, it gets toggled an even number of times and stays False
        # and if it is is outside, it gets toggled an aodd number of times and becomes True. This is known as the Ray Casting Algorithm.
        x, y = point
        inside = False
        vertices = polygon.get_vertices()

        for index, (x1, y1) in enumerate(vertices):
            # Use the current vertex and the next one
            # it wraps around for the final edge
            x2, y2 = vertices[(index + 1) % len(vertices)]
            # it must intersect if the y-coordinate of the point is between the y-coordinates of the edge's endpoints
            if (y1 > y) != (y2 > y):
                # Find the x-coordinate where this edge crosses the horizontal
                # line through the point. 
                # A crossing rightwards is counted as an intersection cause the ray is shot out to the right
                intersection_x = (x2 - x1) * (y - y1) / (y2 - y1) + x1
                if x < intersection_x:
                    inside = not inside

        return inside

    def __find_closest_intersection(self, ray: Ray):
        # loop through all glass shapes
        closest_intersection_point = None
        closest_glass_shape = None
        closest_distance = None
        closest_edge = None
        inside_glass_shape = False
        for glass_shape in self.__scene.get_glass_shapes():
            # check if the glass shape is a polygon
            intersection_points = []
            if isinstance(glass_shape, Polygon):
                # these are shortest distance and closest intersection point for this glass shape
                shortest_distance_glass = None
                closest_intersection_point_glass = None
                edges = glass_shape.get_edges()
                closest_edge_glass = None
                # loop through edges to see which is the closest intersection point
                for edge in edges:
                    intersection_point = self.calculate_intersection(ray, edge)
                    # if there is an intersection point, get get the closest one
                    if intersection_point is None:
                        continue
                    if not any(
                        np.allclose(intersection_point, known_point, atol=1e-9)
                        for known_point in intersection_points
                    ):
                        intersection_points.append(intersection_point)
                    compared_distance = np.linalg.norm(np.array(intersection_point) - np.array(ray.get_start_point()))
                    if shortest_distance_glass is None or compared_distance < shortest_distance_glass:
                        shortest_distance_glass = compared_distance
                        closest_intersection_point_glass = intersection_point
                        closest_edge_glass = edge
                # if the closest intersection point for this glass shape is closer
                # than the other glass shapes, then update the closest intersection point and glass shape
                if shortest_distance_glass is not None and (closest_distance is None or shortest_distance_glass < closest_distance):
                    closest_distance = shortest_distance_glass
                    closest_intersection_point = closest_intersection_point_glass
                    closest_glass_shape = glass_shape
                    closest_edge = closest_edge_glass
            # if the ray is inside the polygon, then the number of intersections should be odd
            # so we can set the ray's refractive index to the glass shape's refractive index
            # this is known as the Ray Casting algorithm
            number_of_intersections = len(intersection_points)
            if number_of_intersections % 2 == 1:
                ray.set_refractive_index(glass_shape.get_refractive_index())
                inside_glass_shape = True

        # Emitted rays are reused when their light source moves. Reset the
        # medium when the start point is no longer inside a glass shape.
        if not inside_glass_shape:
            ray.set_refractive_index(AIR_REFRACTIVE_INDEX)
        return closest_intersection_point, closest_glass_shape, closest_edge


    def calculate_intersection(self, ray: Ray, edge: tuple[tuple[int, int], tuple[int, int]]) -> tuple[float, float] | None:
        # this sets up a system of equations that can be solved by linear algebra
        r = np.array(ray.get_start_point(), dtype=float) # ray start point
        d = np.array(ray.get_direction(), dtype=float) # ray direction vector
        a, b = (np.array(p, dtype=float) for p in edge) # edge endpoints
        e = b - a # edge direction vector

        try:
            # this solves the equation r + t*d = a + u*e for t and u, where t is distance along the ray and u is is the distance along the edge
            t, u = np.linalg.solve(np.column_stack((d, -e)), a - r)
        except np.linalg.LinAlgError:  # singular matrix, so parallel
            return None

        # ensure the solutions are valid, as the value of u can only be between 0 and 1
        # and t must be positive, as the ray is a half line
        if t < 0 or not 0 <= u <= 1:
            return None
        return tuple(r + t * d) # return the intersection point as a tuple of floats
