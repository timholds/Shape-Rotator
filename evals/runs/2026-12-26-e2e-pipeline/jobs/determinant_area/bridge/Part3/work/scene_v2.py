from manim import *
import numpy as np

# ---------------------------------------------------------------- constants
PLANE_ORIGIN = np.array([-4.5, -1.8, 0.0])   # frame point of plane (0, 0)
A_MAT = np.array([[3.0, 1.0], [1.0, 2.0]])
DET_A = A_MAT[0, 0] * A_MAT[1, 1] - A_MAT[0, 1] * A_MAT[1, 0]   # 5
DET_STR = str(int(round(DET_A)))

PANEL_X = 4.3
PANEL_MAX_W = 5.2

N_TILES = 4
SIDE = 1.0 / N_TILES                              # 1/4
SMALL_AREA = SIDE * SIDE                          # 1/16
_v1 = A_MAT @ np.array([SIDE, 0.0])               # (0.75, 0.25)
_v2 = A_MAT @ np.array([0.0, SIDE])               # (0.25, 0.5)
TILE_AREA = _v1[0] * _v2[1] - _v1[1] * _v2[0]      # 0.3125 = 5/16
TILE_NUM = int(round(TILE_AREA * N_TILES * N_TILES))   # 5

DISK_R = 0.5
DISK_C = np.array([0.5, 0.5])
DISK_AREA = np.pi * DISK_R ** 2                   # 0.7854
DISK_AREA_STR = f"{DISK_AREA:.3f}"                 # 0.785
ELLIPSE_AREA_STR = f"{DET_A * DISK_AREA:.2f}"      # 3.93


def panel_line(tex, y):
    m = MathTex(tex, font_size=34)
    if m.width > PANEL_MAX_W:
        m.scale_to_fit_width(PANEL_MAX_W)
    m.move_to([PANEL_X, y, 0])
    return m


def color_matrix_columns(mtex, left_color, right_color):
    """Colour the entries of the matrix in 'X = [[..],[..]]' by column,
    finding the entries by position (between the brackets)."""
    glyphs = mtex[0]
    region = glyphs[2:]          # skip 'X' and '='
    xmin = min(g.get_left()[0] for g in region)
    xmax = max(g.get_right()[0] for g in region)
    entries = [
        g for g in region
        if xmin + 0.15 < g.get_center()[0] < xmax - 0.15
        and g.height < 0.6 * mtex.height
    ]
    if len(entries) != 4:
        raise ValueError(f"expected 4 matrix entries, found {len(entries)}")
    mid = np.mean([g.get_center()[0] for g in entries])
    for g in entries:
        g.set_color(left_color if g.get_center()[0] < mid else right_color)


def caption(text):
    c = Tex(text, font_size=30, color=WHITE)
    if c.width > 13.0:
        c.scale_to_fit_width(13.0)
    c.move_to([0, -3.3, 0])
    return c


class Part3(Scene):
    def construct(self):
        # ------------------------------------------------------------ grid
        plane = NumberPlane(
            x_range=[-2, 6, 1],
            y_range=[-1, 4, 1],
            x_length=8,
            y_length=5,
            background_line_style={
                "stroke_color": BLUE_E,
                "stroke_opacity": 0.5,
                "stroke_width": 2,
            },
            axis_config={"stroke_color": GREY_B, "include_numbers": False},
        )
        plane.shift(PLANE_ORIGIN - plane.c2p(0, 0))
        O = plane.c2p(0, 0)

        def P(x, y):
            return plane.c2p(x, y)

        def hat_arrow(v, color):
            a = Arrow(O, P(v[0], v[1]), buff=0, color=color, stroke_width=6)
            a.set_z_index(2)
            return a

        i_img = A_MAT @ np.array([1.0, 0.0])   # (3, 1)
        j_img = A_MAT @ np.array([0.0, 1.0])   # (1, 2)

        # ------------------------------------------------------------ title
        title = Text("Every area scales by " + DET_STR, font_size=40, color=WHITE)
        title.move_to([0, 3.4, 0])

        # ------------------------------------------------------------ arrows, labels
        i_arrow = hat_arrow((1, 0), GREEN)
        j_arrow = hat_arrow((0, 1), RED)
        i_label = MathTex(r"\hat{\imath}", font_size=26, color=GREEN)
        i_label.next_to(P(1, 0), DR, buff=0.1)
        j_label = MathTex(r"\hat{\jmath}", font_size=26, color=RED)
        j_label.next_to(P(0, 1), LEFT, buff=0.15)
        # sit just above the grid line y = 1 so the line does not cross it
        j_label.shift(UP * (P(0, 1)[1] + 0.08 - j_label.get_bottom()[1]))

        # ------------------------------------------------------------ checkerboard
        tiles = VGroup()
        for jj in range(N_TILES):
            for ii in range(N_TILES):
                sq = Polygon(
                    P(ii * SIDE, jj * SIDE),
                    P((ii + 1) * SIDE, jj * SIDE),
                    P((ii + 1) * SIDE, (jj + 1) * SIDE),
                    P(ii * SIDE, (jj + 1) * SIDE),
                )
                sq.set_fill(YELLOW if (ii + jj) % 2 == 0 else GOLD, opacity=0.6)
                sq.set_stroke(WHITE, width=1)
                tiles.add(sq)
        tile0 = tiles[0]   # the small square at the origin

        # highlight outline of the origin tile after A: vertices
        # (0, 0), (0.75, 0.25), (1, 0.75), (0.25, 0.5), computed from A
        sq0 = [np.array(c) for c in [(0, 0), (SIDE, 0), (SIDE, SIDE), (0, SIDE)]]
        tile_hl = Polygon(*[P(*(A_MAT @ c)) for c in sq0])
        tile_hl.set_stroke(WHITE, width=4).set_fill(opacity=0)
        tile_hl.set_z_index(1)

        # ------------------------------------------------------------ panel
        mat_line = panel_line(
            r"A = \begin{bmatrix} 3 & 1 \\ 1 & 2 \end{bmatrix}", 1.9
        )
        color_matrix_columns(mat_line, GREEN, RED)
        det_line = panel_line(r"\det A = " + DET_STR, 0.4)
        tile_line = panel_line(
            r"\dfrac{1}{16} \;\to\; \dfrac{" + str(TILE_NUM) + r"}{16}", -0.6
        )
        disk_line = panel_line(r"\pi (0.5)^2 \approx " + DISK_AREA_STR, -0.6)
        ellipse_line = panel_line(
            DET_STR + r" \times " + DISK_AREA_STR + r" \approx " + ELLIPSE_AREA_STR,
            -1.6,
        )

        cap1 = caption("Cut the unit square into 16 small squares")
        cap2 = caption(
            "Each small square becomes a tile " + DET_STR + " times bigger"
        )
        cap3 = caption(
            "Curved shapes too: every area is multiplied by " + DET_STR
        )

        # ============================================================ beat 1 (7 s)
        self.play(
            FadeIn(plane),
            FadeIn(title),
            FadeIn(tiles),
            FadeIn(i_arrow),
            FadeIn(j_arrow),
            FadeIn(i_label),
            FadeIn(j_label),
            run_time=1,
        )
        self.play(FadeIn(mat_line), FadeIn(det_line), run_time=1)
        self.play(FadeIn(cap1), run_time=0.5)
        self.wait(4.5)

        # ============================================================ beat 2 (8 s)
        self.play(FadeOut(i_label), FadeOut(j_label), run_time=0.5)
        self.play(
            ApplyMatrix(A_MAT, tiles, about_point=O),
            Transform(i_arrow, hat_arrow(i_img, GREEN)),
            Transform(j_arrow, hat_arrow(j_img, RED)),
            run_time=2,
        )
        self.play(FadeOut(cap1), FadeIn(cap2), run_time=0.5)
        # single out the origin tile: flash it, then keep it outlined
        self.play(Indicate(tile0, color=WHITE, scale_factor=1.5), run_time=1)
        self.play(
            Create(tile_hl),
            tile0.animate.set_fill(YELLOW, opacity=0.95),
            run_time=0.5,
        )
        self.play(Write(tile_line), run_time=1)
        self.wait(2.5)

        # ============================================================ beat 3 (12.5 s)
        self.play(
            FadeOut(tiles),
            FadeOut(tile_hl),
            Transform(i_arrow, hat_arrow((1, 0), GREEN)),
            Transform(j_arrow, hat_arrow((0, 1), RED)),
            run_time=1,
        )
        outline = Polygon(P(0, 0), P(1, 0), P(1, 1), P(0, 1))
        outline.set_stroke(WHITE, width=2).set_fill(opacity=0)
        disk = Circle(radius=DISK_R).move_to(P(DISK_C[0], DISK_C[1]))
        disk.set_fill(YELLOW, opacity=0.5).set_stroke(YELLOW, width=3)
        self.play(
            FadeIn(disk),
            Create(outline),
            FadeOut(cap2),
            FadeIn(cap3),
            run_time=1,
        )
        self.play(FadeOut(tile_line), FadeIn(disk_line), run_time=1)
        self.wait(1.5)
        self.play(
            ApplyMatrix(A_MAT, disk, about_point=O),
            ApplyMatrix(A_MAT, outline, about_point=O),
            Transform(i_arrow, hat_arrow(i_img, GREEN)),
            Transform(j_arrow, hat_arrow(j_img, RED)),
            run_time=2,
        )
        self.wait(0.5)
        self.play(Write(ellipse_line), run_time=1)
        self.wait(4.5)

        # ============================================================ beat 4 (7 s)
        self.play(
            FadeOut(*[m for m in self.mobjects if m is not title]),
            run_time=1,
        )
        statement = MathTex(
            r"\det A = \text{the factor by which } A \text{ scales every area}",
            font_size=40,
        )
        if statement.width > 12.4:
            statement.scale_to_fit_width(12.4)
        statement.move_to([0, 0.2, 0])
        box = SurroundingRectangle(statement, color=YELLOW, buff=0.2)
        self.play(Write(statement), run_time=1.5)
        self.play(Create(box), run_time=1)
        # hands_off: the scene ends on the title and the boxed statement
        self.wait(3.5)
