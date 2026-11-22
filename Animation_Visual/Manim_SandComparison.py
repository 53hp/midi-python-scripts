from manim import *
import random

class SandComparison(Scene):
    def construct(self):
        # Title
        title = Text("Sand Particle Shape and Sandcastle Strength", font_size=36)
        title.to_edge(UP)
        
        # Create two sections for comparison
        left_title = Text("Angular Sand Grains", font_size=24)
        right_title = Text("Round Sand Grains", font_size=24)
        titles = VGroup(left_title, right_title).arrange(RIGHT, buff=4)
        titles.next_to(title, DOWN)
        
        # Create containers
        container_left = Rectangle(height=4, width=3, color=YELLOW_E)
        container_right = Rectangle(height=4, width=3, color=YELLOW_E)
        containers = VGroup(container_left, container_right).arrange(RIGHT, buff=4)
        containers.next_to(titles, DOWN)
        
        # Create angular particles
        n_particles = 20
        angular_particles = VGroup(*[
            RegularPolygon(n=random.randint(5, 7), color=YELLOW)
            .scale(0.2)
            .set_fill(YELLOW, opacity=0.8)
            .rotate(random.uniform(0, PI))
            .move_to([
                container_left.get_center()[0] + random.uniform(-1, 1),
                container_left.get_center()[1] + random.uniform(-1.5, 1.5),
                0
            ])
            for _ in range(n_particles)
        ])
        
        # Create round particles
        round_particles = VGroup(*[
            Circle(radius=0.2, color=YELLOW)
            .set_fill(YELLOW, opacity=0.8)
            .move_to([
                container_right.get_center()[0] + random.uniform(-1, 1),
                container_right.get_center()[1] + random.uniform(-1.5, 1.5),
                0
            ])
            for _ in range(n_particles)
        ])
        
        # Add interaction arrows for angular particles
        angular_arrows = VGroup(*[
            Arrow(
                start=p1.get_center(),
                end=p2.get_center(),
                color=RED,
                buff=0.1,
                max_tip_length_to_length_ratio=0.1
            )
            for p1, p2 in zip(angular_particles[:-1], angular_particles[1:])
            if np.linalg.norm(p1.get_center() - p2.get_center()) < 0.8
        ])
        
        # Labels for interlocking
        interlock_label = Text(
            "Particles interlock\nand resist movement",
            font_size=20,
            color=GREEN
        ).next_to(container_left, DOWN)
        
        no_interlock_label = Text(
            "Particles roll and\ndon't lock together",
            font_size=20,
            color=RED
        ).next_to(container_right, DOWN)
        
        # Add all elements to scene
        self.add(title, titles, containers)
        
        # Show particles appearing
        self.play(
            LaggedStart(*[FadeIn(p) for p in angular_particles]),
            LaggedStart(*[FadeIn(p) for p in round_particles]),
            run_time=2
        )
        
        # Show interlocking arrows
        self.play(
            LaggedStart(*[Create(arrow) for arrow in angular_arrows]),
            run_time=2
        )
        
        # Add explanation text
        explanation = Text(
            "Angular sand grains create stronger sandcastles\n"
            "because they lock together like puzzle pieces",
            font_size=24
        ).to_edge(DOWN)
        
        # Show labels
        self.play(
            Write(interlock_label),
            Write(no_interlock_label),
            Write(explanation)
        )
        
        # Demonstrate movement
        # Angular particles stay mostly in place
        self.play(
            *[Rotate(p, angle=0.1, about_point=p.get_center())
              for p in angular_particles],
            run_time=1
        )
        
        # Round particles roll more
        self.play(
            *[Rotate(p, angle=PI/2, about_point=p.get_center())
              for p in round_particles],
            run_time=1
        )
        
        self.wait(2)

if __name__ == "__main__":
    scene = SandComparison()
    scene.render()