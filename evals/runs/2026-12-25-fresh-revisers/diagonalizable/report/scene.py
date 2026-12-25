from manim import *
import numpy as np

A = np.array([[1.0, 1.0], [0.5, 1.5]])          # = P diag(2, 1/2) P^-1
V1, V2 = np.array([1.0, 1.0]), np.array([2.0, -1.0])
SHEAR = np.array([[1.0, 1.0], [0.0, 1.0]])
ROTATION = np.array([[0.0, -1.0], [1.0, 0.0]])


def p3(v):
    return np.array([v[0], v[1], 0.0])


class Diagonalizable(Scene):
    """Plain Scene: we decide exactly which mobjects a matrix acts on."""

    def caption(self, tex, font_size=32, corner=UL):
        mob = Tex(tex, font_size=font_size).to_corner(corner, buff=0.3)
        mob.add_background_rectangle(opacity=0.85, buff=0.1)
        return mob

    def show(self, *mobs):
        self.play(*[FadeIn(m) for m in mobs])
        self.add_foreground_mobjects(*mobs)

    def hide(self, *mobs):
        self.remove_foreground_mobjects(*mobs)
        self.play(*[FadeOut(m) for m in mobs])

    def transform(self, matrix, run_time=2):
        """Apply `matrix` to the grid, extra grids, and every tracked vector."""
        anims = [ApplyMatrix(matrix, mob, about_point=ORIGIN) for mob in self.moving]
        for vec in self.vectors:
            end = vec.get_end()[:2]
            new_end = matrix @ end
            anims.append(Transform(vec, Arrow(ORIGIN, p3(new_end), buff=0, color=vec.get_color())))
        self.play(*anims, run_time=run_time)

    def construct(self):
        ghost = NumberPlane(background_line_style={"stroke_opacity": 0.25}, axis_config={"stroke_opacity": 0.3})
        # Oversized so the transformed grid (A, shear, quarter turn, and mid-animation) still fills the frame.
        plane = NumberPlane(x_range=(-18, 18, 1), y_range=(-12, 12, 1),
                            background_line_style={"stroke_color": BLUE_D, "stroke_width": 2})
        i_hat = Arrow(ORIGIN, RIGHT, buff=0, color=GREEN)
        j_hat = Arrow(ORIGIN, UP, buff=0, color=RED)
        self.add(ghost, plane, i_hat, j_hat)
        self.moving = [plane]
        self.vectors = [i_hat, j_hat]

        a_label = MathTex(r"A = \begin{bmatrix} 1 & 1 \\ 0.5 & 1.5 \end{bmatrix}", font_size=32)
        a_label.to_corner(UR, buff=0.3).add_background_rectangle(opacity=0.85, buff=0.1)
        intro = self.caption(r"A matrix is a linear map: watch where the grid goes")
        self.show(intro, a_label)
        self.transform(A)
        self.wait()
        messy = self.caption(r"In the standard basis, $\hat\imath$ and $\hat\jmath$ get turned\\"
                             r"and stretched at once: hard to read off")
        self.hide(intro)
        self.show(messy)
        self.wait(1.5)
        self.transform(np.linalg.inv(A))
        self.hide(messy)

        # Eigenvectors: the edges of a parallelogram that A only stretches.
        v1 = Arrow(ORIGIN, p3(V1), buff=0, color=YELLOW)
        v2 = Arrow(ORIGIN, p3(V2), buff=0, color=TEAL)
        v1_label = MathTex("v_1", color=YELLOW, font_size=36)
        v2_label = MathTex("v_2", color=TEAL, font_size=36)
        v1_label.add_updater(lambda m: m.next_to(v1.get_end(), UL, buff=0.1))
        v2_label.add_updater(lambda m: m.next_to(v2.get_end(), DR, buff=0.1))
        para = Polygon(ORIGIN, p3(V1), p3(V1 + V2), p3(V2), color=WHITE, fill_opacity=0.15, stroke_width=2)
        eig = self.caption(r"Eigenvectors: directions that $A$ only stretches")
        self.show(eig)
        self.add(para)                    # layer the parallelogram under every arrow
        self.bring_to_front(i_hat, j_hat)
        self.play(GrowArrow(v1), GrowArrow(v2), FadeIn(para))
        self.show(v1_label, v2_label)
        self.moving.append(para)
        self.vectors += [v1, v2]
        self.transform(A)
        scaled = self.caption(r"$A v_1 = 2 v_1, \quad A v_2 = \tfrac12 v_2$\\"
                              r"the parallelogram's edges just scale")
        self.hide(eig)
        self.show(scaled)
        self.wait(2)
        self.transform(np.linalg.inv(A))
        self.hide(scaled)

        # Change of basis: a grid built from v1, v2.
        eig_grid = VGroup()
        # Teal lines are long enough, and the extra yellow lines (off-screen until A halves
        # their spacing) are there, so the grid still fills the frame after A.
        for k in range(-5, 6):
            eig_grid.add(Line(p3(k * V2 - 8 * V1), p3(k * V2 + 8 * V1), color=YELLOW, stroke_width=1.5, stroke_opacity=0.6))
            eig_grid.add(Line(p3(k * V1 - 10 * V2), p3(k * V1 + 10 * V2), color=TEAL, stroke_width=1.5, stroke_opacity=0.6))
        for k in (-8, -7, -6, 6, 7, 8):
            eig_grid.add(Line(p3(k * V2 - 8 * V1), p3(k * V2 + 8 * V1), color=YELLOW, stroke_width=1.5, stroke_opacity=0.6))
        cob = self.caption(r"Use $v_1, v_2$ as the basis instead.\\"
                           r"$B$ turns standard coordinates into $v$-coordinates")
        self.show(cob)
        self.add(eig_grid)                # layer the v-grid above the plane, under the parallelogram and arrows
        self.bring_to_front(para, *self.vectors)
        self.play(Create(eig_grid), run_time=2)
        self.moving.append(eig_grid)
        self.transform(A)
        diag = MathTex(r"D = B A B^{-1} = \begin{bmatrix} 2 & 0 \\ 0 & \tfrac12 \end{bmatrix}", font_size=32)
        diag.add_background_rectangle(opacity=0.85, buff=0.1)
        # Right-align under A so it stays inside the frame and clear of the stretched parallelogram.
        diag.next_to(a_label, DOWN, buff=0.15, aligned_edge=RIGHT)
        same = self.caption(r"Same map, new coordinates: in the $v$-grid it is\\"
                            r"``stretch by 2, squash by $\tfrac12$'' --- diagonal")
        self.hide(cob)
        self.show(same, diag)
        self.wait(2.5)
        self.transform(np.linalg.inv(A))
        self.hide(same, diag, v1_label, v2_label)
        self.play(FadeOut(eig_grid), FadeOut(para), FadeOut(v1), FadeOut(v2))
        self.moving = [plane]
        self.vectors = [i_hat, j_hat]

        # A shear: one eigenline only.
        s_label = MathTex(r"S = \begin{bmatrix} 1 & 1 \\ 0 & 1 \end{bmatrix}", font_size=32)
        s_label.move_to(a_label).add_background_rectangle(opacity=0.85, buff=0.1)
        self.hide(a_label)
        line = Line(LEFT * 8, RIGHT * 8, color=YELLOW, stroke_width=4)
        shear = self.caption(r"A shear: only one line of eigenvectors")
        self.show(shear, s_label)
        self.add(line)                    # layer the eigenline under i-hat and j-hat
        self.bring_to_front(*self.vectors)
        self.play(Create(line))
        self.moving.append(line)
        self.transform(SHEAR)
        no_basis = self.caption(r"One eigenline cannot make a basis of $\mathbb{R}^2$:\\"
                                r"$S$ is not diagonalizable")
        self.hide(shear)
        self.show(no_basis)
        self.wait(2)
        tri = self.caption(r"But it maps $\{0\} \subset L \subset \mathbb{R}^2$ each into itself.\\"
                           r"A basis that starts along $L$ makes $S$ upper triangular:\\"
                           r"triangularizable, not diagonalizable", font_size=30)
        self.hide(no_basis)
        self.show(tri)
        self.wait(3)
        self.transform(np.linalg.inv(SHEAR))
        self.hide(tri, s_label)
        self.play(FadeOut(line))
        self.moving = [plane]

        # A rotation: no invariant line at all.
        rot = self.caption(r"A quarter turn moves every line:\\"
                           r"over $\mathbb{R}$ it is not even triangularizable")
        self.show(rot)
        self.transform(ROTATION)
        self.wait(1.5)
        self.transform(np.linalg.inv(ROTATION))
        self.hide(rot)

        summary = self.caption(r"Diagonalizable: some basis is only stretched.\\"
                               r"Triangularizable: some chain of subspaces is kept.", font_size=34)
        self.show(summary)
        self.wait(3)
