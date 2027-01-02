from manim import *

class CholeskyDecompositionExplanation(Scene):
    def construct(self):
        # Title
        title = Text("Cholesky Decomposition", font_size=48)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(1)

        # Define the concept
        concept = Text("A positive definite matrix A can be uniquely factored as:", font_size=36)
        concept.next_to(title, DOWN, buff=0.5)
        self.play(Write(concept))
        self.wait(1)

        # Write the formula
        formula = MathTex("A = R^T R", font_size=48)
        formula.next_to(concept, DOWN, buff=0.5)
        self.play(Write(formula))
        self.wait(1)

        # Define R
        r_def = Text("where R is an upper triangular matrix with positive diagonal entries", font_size=36)
        r_def.next_to(formula, DOWN, buff=0.5)
        self.play(Write(r_def))
        self.wait(1)

        # Clear the screen to make room for the example
        self.play(FadeOut(title), FadeOut(concept), FadeOut(formula), FadeOut(r_def))
        self.wait(1)

        # Show example
        example_text = Text("Example: Positive definite matrix A", font_size=36)
        example_text.to_edge(UP)
        self.play(Write(example_text))
        self.wait(1)

        # Display a 2x2 positive definite matrix
        a_matrix = MathTex("A = \\begin{bmatrix} 4 & 2 \\\\ 2 & 2 \\end{bmatrix}", font_size=36)
        a_matrix.next_to(example_text, DOWN, buff=0.5)
        self.play(Write(a_matrix))
        self.wait(1)

        # Show that it's positive definite
        pos_def_explain = Text("A is positive definite because all eigenvalues are positive", font_size=30)
        pos_def_explain.next_to(a_matrix, DOWN, buff=0.5)
        self.play(Write(pos_def_explain))
        self.wait(1)

        # Show R matrix
        r_matrix = MathTex("R = \\begin{bmatrix} 2 & 1 \\\\ 0 & 1 \\end{bmatrix}", font_size=36)
        r_matrix.next_to(pos_def_explain, DOWN, buff=0.5)
        self.play(Write(r_matrix))
        self.wait(1)

        # Show R^T
        r_t = MathTex("R^T = \\begin{bmatrix} 2 & 0 \\\\ 1 & 1 \\end{bmatrix}", font_size=36)
        r_t.next_to(r_matrix, DOWN, buff=0.5)
        self.play(Write(r_t))
        self.wait(1)

        # Show multiplication
        mult_text = Text("Now compute R^T R", font_size=36)
        mult_text.next_to(r_t, DOWN, buff=0.5)
        self.play(Write(mult_text))
        self.wait(1)

        # Show R^T R
        result = MathTex("R^T R = \\begin{bmatrix} 2 & 0 \\\\ 1 & 1 \\end{bmatrix} \\begin{bmatrix} 2 & 1 \\\\ 0 & 1 \\end{bmatrix} = \\begin{bmatrix} 4 & 2 \\\\ 2 & 2 \\end{bmatrix}", font_size=36)
        result.next_to(mult_text, DOWN, buff=0.5)
        self.play(Write(result))
        self.wait(2)

        # Highlight the unique decomposition
        highlight_text = Text("The Cholesky decomposition is unique because R has positive diagonal entries", font_size=36)
        highlight_text.next_to(result, DOWN, buff=0.5)
        self.play(Write(highlight_text))
        self.wait(2)

        # Add a note about why it's unique
        unique_note = Text("Uniqueness: Only one upper triangular matrix with positive diagonal satisfies this", font_size=30)
        unique_note.next_to(highlight_text, DOWN, buff=0.5)
        self.play(Write(unique_note))
        self.wait(2)

        # Final summary
        summary = Text("Summary:\n1. Positive definite matrices can be uniquely factored\n2. This factorization is the Cholesky decomposition\n3. R is upper triangular with positive diagonal", font_size=36)
        summary.next_to(unique_note, DOWN, buff=0.5)
        self.play(Write(summary))
        self.wait(3)

        # Cleanup
        self.play(FadeOut(example_text), FadeOut(a_matrix), FadeOut(pos_def_explain), 
                  FadeOut(r_matrix), FadeOut(r_t), FadeOut(mult_text), FadeOut(result), 
                  FadeOut(highlight_text), FadeOut(unique_note), FadeOut(summary))

        self.wait(1)

