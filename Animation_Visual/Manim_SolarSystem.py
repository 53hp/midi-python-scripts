from manim import *

class SolarSystem(Scene):
    def construct(self):
        # Create the sun
        sun = Circle(radius=0.5, color=YELLOW).set_fill(YELLOW, opacity=0.8)
        
        # Dictionary of planets with their relative distances and colors
        planets = {
            "Mercury": {"distance": 1.0, "color": GRAY, "size": 0.1, "speed": 0.8},
            "Venus": {"distance": 1.5, "color": "#FFE5B4", "size": 0.15, "speed": 0.6},
            "Earth": {"distance": 2.0, "color": BLUE, "size": 0.17, "speed": 0.5},
            "Mars": {"distance": 2.5, "color": RED, "size": 0.14, "speed": 0.4},
            "Jupiter": {"distance": 3.5, "color": "#DAA06D", "size": 0.3, "speed": 0.3},
            "Saturn": {"distance": 4.5, "color": "#F4C430", "size": 0.25, "speed": 0.2},
        }
        
        # Create orbits and planets
        orbits = {}
        planet_dots = {}
        
        for planet, data in planets.items():
            # Create orbit
            orbit = Circle(radius=data["distance"], color=WHITE).set_stroke(opacity=0.3)
            orbits[planet] = orbit
            
            # Create planet
            planet_dot = Circle(radius=data["size"], color=data["color"]).set_fill(data["color"], opacity=0.8)
            # Start each planet at a different position on its orbit
            planet_dot.move_to(orbit.point_at_angle(0))
            planet_dots[planet] = planet_dot

        # Add all elements to the scene
        self.add(sun)
        for orbit in orbits.values():
            self.add(orbit)
        for planet_dot in planet_dots.values():
            self.add(planet_dot)
            
        # Create animation
        rotations = []
        for planet, data in planets.items():
            rotation = Rotate(
                planet_dots[planet],
                angle=TAU,
                about_point=ORIGIN,
                rate_func=linear,
                run_time=10/data["speed"]
            )
            rotations.append(rotation)
        
        # Play all animations together
        self.play(*rotations)

if __name__ == "__main__":
    scene = SolarSystem()
    scene.render()