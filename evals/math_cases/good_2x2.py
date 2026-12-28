from manim import *

class CholeskyDecompositionExplanation(Scene):
    def construct(self):
        # Title
        title = Text("Cholesky Decomposition", font_size=40)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(1)

        # Introduction
        intro = Text("A positive definite matrix can be uniquely factored as", font_size=30)
        intro.next_to(title, DOWN, buff=0.5)
        self.play(Write(intro))
        self.wait(1)

        # Show the formula
        formula = MathTex("A = R^T R", font_size=40)
        formula.next_to(intro, DOWN, buff=0.5)
        self.play(Write(formula))
        self.wait(1)

        # Explanation: what is positive definite?
        pd_explanation = Text("Positive definite matrices have:", font_size=30)
        pd_explanation.next_to(formula, DOWN, buff=0.5)
        self.play(Write(pd_explanation))

        # List properties of positive definite matrices
        prop1 = Text("• All eigenvalues > 0", font_size=28)
        prop2 = Text("• All leading minors > 0", font_size=28)
        prop3 = Text("• xᵀAx > 0 for all x ≠ 0", font_size=28)
        prop1.next_to(pd_explanation, DOWN, buff=0.3)
        prop2.next_to(prop1, DOWN, buff=0.3)
        prop3.next_to(prop2, DOWN, buff=0.3)

        self.play(Write(prop1))
        self.wait(1)
        self.play(Write(prop2))
        self.wait(1)
        self.play(Write(prop3))
        self.wait(2)

        # What is Cholesky decomposition?
        chole_explanation = Text("Cholesky decomposition", font_size=35)
        chole_explanation.next_to(prop3, DOWN, buff=0.5)
        self.play(Write(chole_explanation))
        self.wait(1)

        # Show R is upper triangular
        r_explanation = Text("R is upper triangular with positive diagonal", font_size=30)
        r_explanation.next_to(chole_explanation, DOWN, buff=0.5)
        self.play(Write(r_explanation))
        self.wait(1)

        # Clear previous text to make space for the example
        self.play(FadeOut(title), FadeOut(intro), FadeOut(formula), 
                  FadeOut(pd_explanation), FadeOut(prop1), FadeOut(prop2), FadeOut(prop3),
                  FadeOut(chole_explanation), FadeOut(r_explanation))

        # Show the example
        example = MathTex("A = \\begin{bmatrix} 4 & 2 \\\\ 2 & 5 \\end{bmatrix}", font_size=36)
        example.to_edge(UP).shift(UP * 0.5)
        self.play(Write(example))
        self.wait(1)

        # Show R matrix
        r_matrix = MathTex("R = \\begin{bmatrix} 2 & 1 \\\\ 0 & 2 \\end{bmatrix}", font_size=36)
        r_matrix.next_to(example, DOWN, buff=0.5)
        self.play(Write(r_matrix))
        self.wait(1)

        # Show R^T R = A
        verification = MathTex("R^T R = \\begin{bmatrix} 2 & 0 \\\\ 1 & 2 \\end{bmatrix} \\begin{bmatrix} 2 & 1 \\\\ 0 & 2 \\end{bmatrix} = \\begin{bmatrix} 4 & 2 \\\\ 2 & 5 \\end{bmatrix} = A", font_size=32)
        verification.next_to(r_matrix, DOWN, buff=0.5)
        self.play(Write(verification))
        self.wait(2)

        # Explanation of why unique
        unique_explanation = Text("This decomposition is unique because:", font_size=30)
        unique_explanation.next_to(verification, DOWN, buff=0.5)
        self.play(Write(unique_explanation))
        self.wait(1)

        # Point out the key condition
        unique_props = Text("• R has positive diagonal entries", font_size=28)
        unique_props.next_to(unique_explanation, DOWN, buff=0.3)
        self.play(Write(unique_props))
        self.wait(1)

        # Summary
        summary = Text("Therefore, positive definite matrices have a unique Cholesky decomposition", font_size=32)
        summary.next_to(unique_props, DOWN, buff=0.5)
        self.play(Write(summary))
        self.wait(2)

        # Fade out all elements
        self.play(FadeOut(example), FadeOut(r_matrix), FadeOut(verification), 
                  FadeOut(unique_explanation), FadeOut(unique_props), FadeOut(summary))
        self.wait(1)

