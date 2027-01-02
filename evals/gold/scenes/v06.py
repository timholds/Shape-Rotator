from manim import *

class CholeskyDecomposition(Scene):
    def construct(self):
        # Title
        title = Text("Why can a positive definite matrix be uniquely factored as A = R^T R?")
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(1)

        # Define a simple positive definite matrix A
        A = Matrix([[-2, 1], [1, 3]])
        A_matrix = Matrix([[2, 1], [1, 3]])
        A_text = MathTex(r"A = \begin{bmatrix} 2 & 1 \\ 1 & 3 \end{bmatrix}")
        A_text.next_to(A_matrix, DOWN, buff=0.5)
        self.play(Write(A_matrix))
        self.play(Write(A_text))
        self.wait(1)

        # Explain positive definiteness
        pos_def_text = MathTex(r"\text{A is positive definite } \iff \mathbf{x}^T A \mathbf{x} > 0 \text{ for all } \mathbf{x} \neq \mathbf{0}")
        pos_def_text.next_to(A_text, DOWN, buff=0.5)
        self.play(Write(pos_def_text))
        self.wait(1)

        # Cholesky decomposition: A = R^T R
        R = Matrix([["sqrt(2)", "0"], ["1/sqrt(2)", "sqrt(2/3)"]])
        R_text = MathTex(r"R = \begin{bmatrix} \sqrt{2} & 0 \\ 1/\sqrt{2} & \sqrt{2/3} \end{bmatrix}")
        R_text.next_to(pos_def_text, DOWN, buff=0.5)
        self.play(Write(R_text))
        self.wait(1)

        # Show R^T R
        R_transpose = Matrix([["sqrt(2)", "1/sqrt(2)"], ["0", "sqrt(2/3)"]])
        R_transpose_text = MathTex(r"R^T = \begin{bmatrix} \sqrt{2} & 1/\sqrt{2} \\ 0 & \sqrt{2/3} \end{bmatrix}")
        R_transpose_text.next_to(R_text, RIGHT, buff=0.5)
        self.play(Write(R_transpose_text))
        self.wait(1)

        # Compute R^T R
        R_transpose_R = Matrix([[2, 1], [1, 3]])
        R_transpose_R_text = MathTex(r"R^T R = \begin{bmatrix} 2 & 1 \\ 1 & 3 \end{bmatrix}")
        R_transpose_R_text.next_to(R_transpose_text, DOWN, buff=0.5)
        self.play(Write(R_transpose_R_text))
        self.wait(1)

        # Explain uniqueness
        uniqueness_text = MathTex(r"\text{If } A = R_1^T R_1 = R_2^T R_2, \text{ then } R_1 = R_2 \text{ (if } R_1, R_2 \text{ upper triangular with positive diagonal)}")
        uniqueness_text.next_to(R_transpose_R_text, DOWN, buff=0.5)
        self.play(Write(uniqueness_text))
        self.wait(2)

        # Summary
        summary = Text("Cholesky Decomposition is unique for positive definite matrices")
        summary.move_to(self.camera.frame_center)
        self.play(Write(summary))
        self.wait(2)

        # Clean up
        self.play(FadeOut(title), FadeOut(A_matrix), FadeOut(A_text), FadeOut(pos_def_text), FadeOut(R_text), FadeOut(R_transpose_text), FadeOut(R_transpose_R_text), FadeOut(uniqueness_text), FadeOut(summary))
        self.wait(1)

        # End
        end_text = Text("Thanks for watching!")
        end_text.move_to(self.camera.frame_center)
        self.play(Write(end_text))
        self.wait(2)
        self.play(FadeOut(end_text))

