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
        # Reaches well past the frame so A, S, the quarter turn (and every in-between
        # matrix of those animations) still leave the whole frame covered by grid lines.
        plane = NumberPlane(x_range=(-16, 16, 1), y_range=(-13, 13, 1),
                            background_line_style={"stroke_color": BLUE_D, "stroke_width": 2})
        i_hat = Arrow(ORIGIN, RIGHT, buff=0, color=GREEN)
        j_hat = Arrow(ORIGIN, UP, buff=0, color=RED)
        self.add(ghost, plane, i_hat, j_hat)
        self.moving = [plane]
        self.vectors = [i_hat, j_hat]

        a_label = MathTex(r"A = \begin{bmatrix} 1 & 1 \\ 0.5 & 1.5 \end{bmatrix}", font_size=36)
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
        v1_label = MathTex("v_1", color=YELLOW, font_size=36).add_background_rectangle(opacity=0.85, buff=0.05)
        v2_label = MathTex("v_2", color=TEAL, font_size=36).add_background_rectangle(opacity=0.85, buff=0.05)
        v1_label.add_updater(lambda m: m.next_to(v1.get_end(), UL, buff=0.1))
        v2_label.add_updater(lambda m: m.next_to(v2.get_end(), DR, buff=0.1))
        para = Polygon(ORIGIN, p3(V1), p3(V1 + V2), p3(V2), color=WHITE, fill_opacity=0.15, stroke_width=2)
        eig = self.caption(r"Eigenvectors: directions that $A$ only stretches")
        self.show(eig)
        self.bring_to_back(ghost, plane, para)  # parallelogram behind the arrows, above the grid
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
        # A halves the v2-coordinate, so the v1-lines and the reach of the v2-lines must go
        # twice as far for the grid to still cover the frame after A.
        for k in range(-8, 9):
            eig_grid.add(Line(p3(k * V2 - 8 * V1), p3(k * V2 + 8 * V1), color=YELLOW, stroke_width=1.5, stroke_opacity=0.6))
            if abs(k) <= 6:
                eig_grid.add(Line(p3(k * V1 - 8 * V2), p3(k * V1 + 8 * V2), color=TEAL, stroke_width=1.5, stroke_opacity=0.6))
        cob = self.caption(r"Use $v_1, v_2$ as the basis instead.\\"
                           r"$B$ turns standard coordinates into $v$-coordinates")
        self.show(cob)
        self.bring_to_back(ghost, plane, eig_grid)  # new grid under the parallelogram and arrows
        self.play(Create(eig_grid), run_time=2)
        self.moving.append(eig_grid)
        self.transform(A)
        diag = MathTex(r"D = B A B^{-1} = \begin{bmatrix} 2 & 0 \\ 0 & \tfrac12 \end{bmatrix}", font_size=36)
        # Bottom-right corner: centred under A it ran off the right edge, and right-aligned
        # under A its box would sit over the parallelogram's corner at (3, 1.5) after A.
        diag.to_corner(DR, buff=0.3).add_background_rectangle(opacity=0.85, buff=0.1)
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
        s_label = MathTex(r"S = \begin{bmatrix} 1 & 1 \\ 0 & 1 \end{bmatrix}", font_size=36)
        s_label.move_to(a_label).add_background_rectangle(opacity=0.85, buff=0.1)
        self.hide(a_label)
        line = Line(LEFT * 8, RIGHT * 8, color=YELLOW, stroke_width=4)
        shear = self.caption(r"A shear: only one line of eigenvectors")
        self.show(shear, s_label)
        self.bring_to_back(ghost, plane, line)  # eigenline under i_hat, which lies on it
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
