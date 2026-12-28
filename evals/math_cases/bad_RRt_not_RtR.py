from manim import *

class CholeskyDecomposition(Scene):
    def construct(self):
        # Title
        title = Text("Cholesky Decomposition", font_size=48, color=BLUE)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(1)

        # Define the statement
        statement = Text(
            "A positive definite matrix A can be uniquely factored as A = R^T R,",
            font_size=36
        )
        statement2 = Text(
            "where R is an upper triangular matrix with positive diagonal entries.",
            font_size=36
        )
        statement.move_to(ORIGIN)
        statement2.next_to(statement, DOWN)
        
        self.play(Write(statement))
        self.wait(1)
        self.play(Write(statement2))
        self.wait(2)
        
        # Explanation: What is a positive definite matrix?
        explanation1 = Text(
            "A matrix A is positive definite if for any non-zero vector x,",
            font_size=30
        )
        explanation2 = MathTex(r"x^T A x > 0", font_size=40).next_to(explanation1, DOWN)
        explanation1.next_to(statement2, DOWN, buff=0.5)
        
        self.play(Write(explanation1))
        self.wait(1)
        self.play(Write(explanation2))
        self.wait(2)
        
        # Show that A = R^T R implies positive definiteness
        implication = Text(
            "If A = R^T R, then for any non-zero x:",
            font_size=30
        )
        implication2 = MathTex(r"x^T A x = x^T R^T R x = (R x)^T (R x) = \|R x\|^2 > 0", font_size=40).next_to(implication, DOWN)
        implication.next_to(explanation2, DOWN, buff=0.5)
        
        self.play(Write(implication))
        self.wait(1)
        self.play(Write(implication2))
        self.wait(2)
        
        # Show that R is upper triangular with positive diagonal
        r_matrix = Matrix(
            [[1, 2, 3],
             [0, 4, 5],
             [0, 0, 6]],
            element_to_mobject_config={"font_size": 30},
            h_buff=1.8,
            v_buff=0.8
        ).to_edge(RIGHT).shift(UP*1.5)
        r_label = Text("R (upper triangular)", font_size=28).next_to(r_matrix, DOWN)
        
        self.play(Write(r_matrix))
        self.play(Write(r_label))
        self.wait(1)
        
        # Show R^T
        r_t = Matrix(
            [[1, 0, 0],
             [2, 4, 0],
             [3, 5, 6]],
            element_to_mobject_config={"font_size": 30},
            h_buff=1.8,
            v_buff=0.8
        ).next_to(r_matrix, LEFT, buff=1)
        r_t_label = Text("R^T", font_size=28).next_to(r_t, DOWN)
        
        self.play(Write(r_t))
        self.play(Write(r_t_label))
        self.wait(1)
        
        # Compute A = R^T R
        a_matrix = Matrix(
            [[14, 26, 35],
             [26, 41, 61],
             [35, 61, 94]],
            element_to_mobject_config={"font_size": 30},
            h_buff=1.8,
            v_buff=0.8
        ).next_to(r_t, LEFT, buff=1.5)
        a_label = Text("A = R^T R", font_size=28).next_to(a_matrix, DOWN)
        
        self.play(Write(a_matrix))
        self.play(Write(a_label))
        self.wait(2)
        
        # Emphasize positive definiteness of A
        a_positive = Text(
            "A is positive definite since diagonal entries are positive and it's symmetric",
            font_size=30
        ).next_to(a_label, DOWN, buff=0.5)
        
        self.play(Write(a_positive))
        self.wait(2)
        
        # Highlight the uniqueness
        uniqueness = Text(
            "This decomposition is unique if we require R to have positive diagonal entries.",
            font_size=30
        ).next_to(a_positive, DOWN, buff=0.5)
        
        self.play(Write(uniqueness))
        self.wait(3)
        
        # Final summary
        summary = Text(
            "The Cholesky decomposition exists and is unique for positive definite matrices.",
            font_size=36,
            color=GREEN
        ).next_to(uniqueness, DOWN, buff=0.5)
        
        self.play(Write(summary))
        self.wait(2)
        
        # Clear all elements
        self.play(
            FadeOut(title),
            FadeOut(statement),
            FadeOut(statement2),
            FadeOut(explanation1),
            FadeOut(explanation2),
            FadeOut(implication),
            FadeOut(implication2),
            FadeOut(r_matrix),
            FadeOut(r_label),
            FadeOut(r_t),
            FadeOut(r_t_label),
            FadeOut(a_matrix),
            FadeOut(a_label),
            FadeOut(a_positive),
            FadeOut(uniqueness),
            FadeOut(summary)
        )
        
        self.wait(1)

