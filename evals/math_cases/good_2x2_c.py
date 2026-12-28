from manim import *

class CholeskyDecompositionExplanation(Scene):
    def construct(self):
        # Title
        title = Text("Cholesky Decomposition", font_size=48, color=BLUE)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(1)

        # Define the concept
        intro = Text(
            "For a positive definite matrix A,\n"
            "there exists a unique upper triangular matrix R\n"
            "with positive diagonal entries such that\n"
            "A = R^T R",
            font_size=36
        )
        intro.next_to(title, DOWN, buff=0.5)
        self.play(Write(intro))
        self.wait(2)

        # Explanation of positive definite matrices
        pos_def_text = Text(
            "A matrix A is positive definite if:\n"
            "1. A is symmetric (A = A^T)\n"
            "2. For all non-zero vectors x, x^T A x > 0",
            font_size=30
        )
        pos_def_text.next_to(intro, DOWN, buff=0.5)
        self.play(Write(pos_def_text))
        self.wait(2)

        # Show a 2x2 example
        example_matrix = MathTex(
            "A = \\begin{bmatrix} 4 & 2 \\\\ 2 & 3 \\end{bmatrix}"
        )
        example_matrix.next_to(pos_def_text, DOWN, buff=0.5)
        self.play(Write(example_matrix))
        self.wait(1)

        # Show symmetry
        sym_check = Text("Symmetric? A^T = A", color=GREEN)
        sym_check.next_to(example_matrix, RIGHT, buff=0.5)
        self.play(Write(sym_check))
        self.wait(1)

        # Show positive definiteness condition
        pos_def_check = Text("Positive definite? x^T A x > 0 for x ≠ 0", color=GREEN)
        pos_def_check.next_to(example_matrix, LEFT, buff=0.5)
        self.play(Write(pos_def_check))
        self.wait(1)

        # Move to Cholesky decomposition
        self.play(FadeOut(pos_def_text), FadeOut(sym_check), FadeOut(pos_def_check))
        self.wait(1)

        # Cholesky decomposition statement
        cholesky_statement = Text(
            "Cholesky Decomposition:\n"
            "A = R^T R\n"
            "where R is upper triangular\n"
            "with positive diagonal entries",
            font_size=36
        )
        cholesky_statement.next_to(example_matrix, DOWN, buff=0.5)
        self.play(Write(cholesky_statement))
        self.wait(2)

        # Calculate Cholesky decomposition of the example
        # A = [[4, 2], [2, 3]]
        # Let R = [[r11, r12], [0, r22]]
        # A = R^T R = [[r11, 0], [r12, r22]] [[r11, r12], [0, r22]]
        # = [[r11², r11r12], [r11r12, r12² + r22²]]
        
        # So:
        # r11² = 4 → r11 = 2 (positive)
        # r11r12 = 2 → 2r12 = 2 → r12 = 1
        # r12² + r22² = 3 → 1 + r22² = 3 → r22² = 2 → r22 = √2

        r_matrix = MathTex(
            "R = \\begin{bmatrix} 2 & 1 \\\\ 0 & \\sqrt{2} \\end{bmatrix}"
        )
        r_matrix.next_to(cholesky_statement, DOWN, buff=0.5)
        self.play(Write(r_matrix))
        self.wait(1)

        # Show that R^T R = A
        verification = MathTex(
            "R^T R = \\begin{bmatrix} 2 & 0 \\\\ 1 & \\sqrt{2} \\end{bmatrix} "
            "\\begin{bmatrix} 2 & 1 \\\\ 0 & \\sqrt{2} \\end{bmatrix} "
            "= \\begin{bmatrix} 4 & 2 \\\\ 2 & 3 \\end{bmatrix} = A"
        )
        verification.next_to(r_matrix, DOWN, buff=0.5)
        self.play(Write(verification))
        self.wait(2)

        # Explanation of uniqueness
        uniqueness = Text(
            "Uniqueness:\n"
            "The positive diagonal constraint ensures uniqueness\n"
            "because we take the positive square root of diagonal entries",
            font_size=30
        )
        uniqueness.next_to(verification, DOWN, buff=0.5)
        self.play(Write(uniqueness))
        self.wait(2)

        # Final summary
        summary = Text(
            "Summary:\n"
            "1. Positive definite matrices are symmetric with positive quadratic forms\n"
            "2. Cholesky decomposition always exists for positive definite matrices\n"
            "3. The positive diagonal constraint ensures uniqueness\n"
            "4. This provides a unique factorization A = R^T R",
            font_size=30
        )
        summary.next_to(uniqueness, DOWN, buff=0.5)
        self.play(Write(summary))
        self.wait(3)

        # Fade out all elements
        self.play(FadeOut(title), FadeOut(intro), FadeOut(cholesky_statement), 
                  FadeOut(r_matrix), FadeOut(verification), FadeOut(uniqueness), 
                  FadeOut(summary))
        self.wait(1)

