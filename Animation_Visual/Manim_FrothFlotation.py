from manim import *
import random

class FrothFlotation(Scene):
    def construct(self):
        # Create flotation cell
        cell = Rectangle(height=5, width=4, color=BLUE).set_stroke(opacity=1)
        water = Rectangle(height=4, width=4, color=BLUE).set_fill(BLUE, opacity=0.2)
        water.move_to(cell.get_bottom())
        
        # Create initial setup
        self.add(cell, water)
        
        # Create particles
        n_particles = 20
        valuable_particles = VGroup(*[
            Circle(radius=0.1, color=GOLD)
            .set_fill(GOLD, opacity=0.8)
            .move_to([random.uniform(-1.5, 1.5), random.uniform(-2, 0), 0])
            for _ in range(n_particles)
        ])
        
        waste_particles = VGroup(*[
            Circle(radius=0.1, color=GRAY)
            .set_fill(GRAY, opacity=0.8)
            .move_to([random.uniform(-1.5, 1.5), random.uniform(-2, 0), 0])
            for _ in range(n_particles)
        ])
        
        # Create bubbles
        bubbles = VGroup(*[
            Circle(radius=0.15, color=WHITE)
            .set_fill(WHITE, opacity=0.3)
            .move_to([random.uniform(-1.5, 1.5), -2.5, 0])
            for _ in range(15)
        ])
        
        # Add all elements
        self.add(valuable_particles, waste_particles)
        self.add(bubbles)
        
        # Create froth layer at top
        froth = VGroup(*[
            Circle(radius=random.uniform(0.2, 0.3), color=WHITE)
            .set_fill(WHITE, opacity=0.3)
            .move_to([random.uniform(-1.8, 1.8), 1.8, 0])
            for _ in range(10)
        ])
        
        # Animation
        # 1. Bubble rising animation
        bubble_rises = [
            MoveAlongPath(
                bubble,
                VMobject().set_points_smoothly([
                    bubble.get_center(),
                    [bubble.get_center()[0], 1.5, 0]
                ])
            )
            for bubble in bubbles
        ]
        
        # 2. Valuable particle attachment and rising
        particle_rises = [
            MoveAlongPath(
                particle,
                VMobject().set_points_smoothly([
                    particle.get_center(),
                    [particle.get_center()[0], 1.5, 0]
                ])
            )
            for particle in valuable_particles
        ]
        
        # 3. Waste particles sinking
        particle_sinks = [
            MoveAlongPath(
                particle,
                VMobject().set_points_smoothly([
                    particle.get_center(),
                    [particle.get_center()[0], -2, 0]
                ])
            )
            for particle in waste_particles
        ]
        
        # Run animations
        self.play(
            *bubble_rises,
            *particle_rises,
            *particle_sinks,
            run_time=4
        )
        
        # Add froth formation
        self.play(FadeIn(froth))
        
        # Add labels
        froth_label = Text("Froth Layer\n(Valuable Minerals)", font_size=24).next_to(cell, RIGHT)
        tailings_label = Text("Tailings\n(Waste Minerals)", font_size=24).next_to(cell, LEFT)
        
        self.play(
            Write(froth_label),
            Write(tailings_label)
        )
        
        # Hold final state
        self.wait(2)

if __name__ == "__main__":
    scene = FrothFlotation()
    scene.render()