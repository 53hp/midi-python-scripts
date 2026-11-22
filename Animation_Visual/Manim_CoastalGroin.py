from manim import *
import random

class GroinAnimation(Scene):
    def construct(self):
        # Create the shoreline and lake
        shoreline = Line([-6, 0, 0], [6, 0, 0], color=YELLOW_E)
        lake = Rectangle(width=12, height=3, color=BLUE)
        lake.set_fill(BLUE, opacity=0.3)
        lake.move_to([0, 1.5, 0])  # Move lake up to align with shoreline
        
        # Create groin structure - now truly perpendicular
        groin = Line([0, 0, 0], [0, 2, 0], color=GRAY)
        groin.set_stroke(width=10)  # Make groin thicker and more visible
        
        # Create sand particles
        n_particles = 40
        sand_particles = VGroup(*[
            Circle(radius=0.05, color=YELLOW)
            .set_fill(YELLOW, opacity=0.8)
            .move_to([random.uniform(-6, -1), random.uniform(0.2, 0.8), 0])
            for _ in range(n_particles)
        ])
        
        # Create wave arrows showing littoral drift
        arrows = VGroup(*[
            Arrow(
                start=[-4 + i, 0.5, 0],
                end=[-3 + i, 0.5, 0],
                color=WHITE,
                buff=0
            ).set_opacity(0.5)
            for i in range(7)
        ])
        
        # Add title and initial elements
        title = Text("Groin Effect on Littoral Drift", font_size=36)
        title.to_edge(UP)
        drift_label = Text("Littoral Drift Direction", font_size=24, color=WHITE)
        drift_label.next_to(arrows, DOWN)
        
        self.add(lake, shoreline, groin, title)
        self.add(arrows, drift_label)
        self.add(sand_particles)
        
        # Animate sand particles moving along shore
        animations = []
        for particle in sand_particles:
            start_pos = particle.get_center()
            if start_pos[0] < 0:  # If particle is left of groin
                # Create curved path for particle
                end_x = -0.2 if start_pos[0] < -2 else start_pos[0] + 2
                end_y = start_pos[1]
                
                path = VMobject()
                path.set_points_smoothly([
                    start_pos,
                    [start_pos[0] + 2, start_pos[1], 0],
                    [end_x, end_y, 0]
                ])
                
                anim = MoveAlongPath(particle, path)
                animations.append(anim)
        
        # Play animations in sequence to show continuous flow
        self.play(
            *animations,
            run_time=5,
            rate_func=linear
        )
        
        # Add explanatory labels
        accum_label = Text("Sand\nAccumulation", font_size=24, color=YELLOW)
        accum_label.next_to(groin, LEFT)
        erosion_label = Text("Erosion", font_size=24, color=RED)
        erosion_label.next_to(groin, RIGHT)
        
        explanation = Text(
            "Groins trap sand moving in littoral drift,\n"
            "causing beach widening upstream but erosion downstream",
            font_size=20
        ).to_edge(DOWN)
        
        self.play(
            Write(accum_label),
            Write(erosion_label),
            Write(explanation)
        )
        
        self.wait(2)

if __name__ == "__main__":
    scene = GroinAnimation()
    scene.render()