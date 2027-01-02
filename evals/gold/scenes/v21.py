from manim import *

class CholeskyDecompositionExplanation(Scene):
    def construct(self):
        # Title
        title = Text("Cholesky Decomposition: A = R^T R", font_size=36)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(1)

        # Define positive definite matrix
        pd_text = Text("Positive Definite Matrix", font_size=30)
        pd_text.to_edge(LEFT).shift(UP * 1.5)
        pd_desc = Text("A symmetric matrix A where x^T A x > 0 for all x ≠ 0", font_size=24)
        pd_desc.next_to(pd_text, DOWN)
        self.play(Write(pd_text))
        self.play(Write(pd_desc))
        self.wait(1)

        # Show example matrix A
        A_matrix = Matrix([
            [4, 12, -16],
            [12, 37, -43],
            [-16, -43, 98]
        ]).scale(0.7).to_edge(LEFT).shift(DOWN * 0.5)
        A_label = Text("Example: A", font_size=24).next_to(A_matrix, UP)
        self.play(Write(A_label))
        self.play(Write(A_matrix))
        self.wait(1)

        # Explain Cholesky decomposition
        cholesky_text = Text("Cholesky Decomposition", font_size=30)
        cholesky_text.to_edge(RIGHT).shift(UP * 1)
        cholesky_eq = MathTex("A = R^T R", font_size=36)
        cholesky_eq.next_to(cholesky_text, DOWN)
        self.play(Write(cholesky_text))
        self.play(Write(cholesky_eq))
        self.wait(1)

        # Show R matrix
        R_matrix = Matrix([
            [2, 6, -8],
            [0, 1, -5],
            [0, 0, 3]
        ]).scale(0.7).next_to(cholesky_eq, DOWN).shift(RIGHT * 0.5)
        R_label = Text("R", font_size=24).next_to(R_matrix, UP)
        self.play(Write(R_label))
        self.play(Write(R_matrix))
        self.wait(1)

        # Add explanation of R's properties
        R_properties = Text("R is upper triangular with positive diagonal entries", font_size=24)
        R_properties.next_to(cholesky_eq, RIGHT)
        self.play(Write(R_properties))
        self.wait(1)

        # Transition to uniqueness explanation
        self.play(FadeOut(cholesky_text), FadeOut(cholesky_eq), FadeOut(R_label), FadeOut(R_matrix), FadeOut(R_properties))
        self.wait(0.5)

        # Show uniqueness explanation
        uniqueness_text = Text("Uniqueness follows from positive diagonal entries", font_size=28)
        uniqueness_text.to_edge(UP)
        self.play(Write(uniqueness_text))
        self.wait(1)

        # Add key reasoning
        reasoning = Text("Each diagonal entry in R is positive, so no sign ambiguity", font_size=24)
        reasoning.next_to(uniqueness_text, DOWN)
        self.play(Write(reasoning))
        self.wait(1)

        # Final summary
        summary = Text("Thus, every positive definite A has a unique Cholesky decomposition", font_size=26)
        summary.next_to(reasoning, DOWN)
        self.play(Write(summary))
        self.wait(2)

        # Fade out all elements
        self.play(FadeOut(title), FadeOut(pd_text), FadeOut(pd_desc), FadeOut(A_label), FadeOut(A_matrix), 
                  FadeOut(uniqueness_text), FadeOut(reasoning), FadeOut(summary))
        self.wait(1)

