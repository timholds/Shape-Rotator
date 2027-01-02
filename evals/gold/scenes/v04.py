from manim import *

class CholeskyDecompositionExplanation(Scene):
    def construct(self):
        # Title
        title = Text("Cholesky Decomposition", font_size=48)
        title.to_edge(UP)
        self.play(Write(title))
        self.wait(1)

        # Introduction
        intro = Text("Why can a positive definite matrix be uniquely factored as:", font_size=36)
        intro.next_to(title, DOWN, buff=0.5)
        self.play(Write(intro))

        # Equation
        equation = MathTex("A = R^T R", font_size=48)
        equation.next_to(intro, DOWN, buff=0.5)
        self.play(Write(equation))

        # Explanation of conditions
        conditions = VGroup(
            Text("Where:", font_size=36),
            Text("• A is positive definite", font_size=36),
            Text("• R is upper triangular with positive diagonal", font_size=36)
        )
        conditions.arrange(DOWN, buff=0.3)
        conditions.next_to(equation, DOWN, buff=0.5)
        self.play(Write(conditions))

        # Highlight key terms
        self.play(
            conditions[0].animate.set_color(YELLOW),
            conditions[1].animate.set_color(GREEN),
            conditions[2].animate.set_color(RED)
        )

        # Visual explanation of positive definiteness
        self.wait(1)
        self.play(FadeOut(conditions))

        # Visual proof sketch with tight layout
        proof = VGroup(
            Text("Proof Sketch:", font_size=36).set_color(BLUE),
            Text("1. A positive definite matrix has all positive eigenvalues.", font_size=36),
            Text("2. A positive definite matrix can be diagonalized as A = QΛQᵀ.", font_size=36),
            Text("3. Let Λ = D² where D is diagonal with positive entries.", font_size=36),
            Text("4. Then A = QD²Qᵀ = (QD)(DQᵀ) = (QD)(QD)ᵀ.", font_size=36),
            Text("5. Let R = QD, then A = RᵀR.", font_size=36),
            Text("6. R is upper triangular (via Gram-Schmidt process).", font_size=36),
            Text("7. R's diagonal entries are positive (by construction).", font_size=36)
        )
        proof.arrange(DOWN, buff=0.25)
        proof.next_to(title, DOWN, buff=0.3)
        
        # Clear previous text to make room
        self.play(FadeOut(intro), FadeOut(equation))
        
        # Write proof step by step
        for i in range(len(proof)):
            self.wait(0.5)
            self.play(Write(proof[i]))
        
        # Highlight key steps
        self.wait(1)
        for i in range(1, len(proof)):
            self.play(proof[i].animate.set_color(GREEN))

        # Final conclusion (positioned below the proof)
        conclusion = Text("Therefore, the Cholesky decomposition exists and is unique.", font_size=36)
        conclusion.next_to(proof, DOWN, buff=0.3)
        self.play(Write(conclusion))
        self.play(conclusion.animate.set_color(RED))

        # Fade out
        self.play(
            FadeOut(title),
            FadeOut(proof),
            FadeOut(conclusion)
        )
        self.wait(0.5)

