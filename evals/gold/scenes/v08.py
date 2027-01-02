from manim import *

class CholeskyDecompositionExplanation(Scene):
    def construct(self):
        # Title slide
        title = Text("Positive Definite Matrices")
        self.slide("Introduction", title)

        # Cholesky decomposition explanation
        cholesky_title = Text("Cholesky Decomposition")
        cholesky_eq = MathTex(r"A = R^T R")
        cholesky_desc = Text("where R is upper triangular with positive diagonal entries")
        self.slide("Cholesky Decomposition", VGroup(cholesky_title, cholesky_eq, cholesky_desc).arrange(DOWN))

        # Example matrix
        example_title = Text("Example Matrix")
        a_matrix = MathTex(r"A = \begin{bmatrix} 4 & 1 \\ 1 & 3 \end{bmatrix}")
        self.slide("Example Matrix", VGroup(example_title, a_matrix))

        # Cholesky factor
        r_matrix = MathTex(r"R = \begin{bmatrix} 2 & 0.5 \\ 0 & \sqrt{2.75} \end{bmatrix}")
        self.slide("Cholesky Factor", r_matrix)

        # Verification
        verification_title = Text("Verification")
        check_eq = MathTex(r"R^T R = \begin{bmatrix} 2 & 0 \\ 0.5 & \sqrt{2.75} \end{bmatrix} \begin{bmatrix} 2 & 0.5 \\ 0 & \sqrt{2.75} \end{bmatrix} = \begin{bmatrix} 4 & 1 \\ 1 & 3 \end{bmatrix} = A")
        self.slide("Verification", VGroup(verification_title, check_eq))

        # Uniqueness explanation
        uniqueness_title = Text("Uniqueness")
        uniqueness_points = Text("Uniqueness comes from:\n1. Positive diagonal entries\n2. Upper triangular form")
        self.slide("Uniqueness", VGroup(uniqueness_title, uniqueness_points))

        # Conclusion
        conclusion_title = Text("Conclusion")
        conclusion_text = MathTex(r"\text{Thus, positive definite matrices have a unique Cholesky decomposition: } A = R^T R")
        conclusion_desc = Text("with R upper triangular and positive diagonal")
        self.slide("Conclusion", VGroup(conclusion_title, conclusion_text, conclusion_desc))


def _check_frame(self):
    frame = getattr(self.camera, "frame", None)
    cx, cy = (frame.get_x(), frame.get_y()) if frame else (0, 0)
    w, h = (frame.width, frame.height) if frame else (config.frame_width, config.frame_height)
    seen = self.__dict__.setdefault("_seen", {})
    for m in self.mobjects:
        if m is frame or m.has_no_points() and not m.submobjects:
            continue
        l, r, b, t = m.get_left()[0] - cx, m.get_right()[0] - cx, m.get_bottom()[1] - cy, m.get_top()[1] - cy
        name = getattr(m, "original_text", None) or getattr(m, "tex_string", None) or type(m).__name__
        visible = l < w / 2 and r > -w / 2 and b < h / 2 and t > -h / 2
        entry = seen.setdefault(id(m), [name[:60], self.renderer.time, False])
        entry[2] |= visible
        if visible and (l < -w / 2 - .05 or r > w / 2 + .05 or b < -h / 2 - .05 or t > h / 2 + .05):
            _note(f"t={self.renderer.time:.1f}s: {entry[0]!r} is cut off by the frame edge")

def _note(line):
    with open("offscreen.txt", "a") as f:
        f.write(line + "\n")

def _wrap(orig, after):
    def run(self, *a, **k):
        out = orig(self, *a, **k)
        if not isinstance(self, ThreeDScene):
            after(self)
        return out
    return run

def _report_unseen(self):
    for name, t, visible in self.__dict__.get("_seen", {}).values():
        if not visible:
            _note(f"t={t:.1f}s: {name!r} is entirely off-screen and never comes into view")

Scene.play = _wrap(Scene.play, _check_frame)
Scene.wait = _wrap(Scene.wait, _check_frame)
Scene.tear_down = _wrap(Scene.tear_down, _report_unseen)

def _slide(self, title, *items, wait=2):
    if self.mobjects:
        self.play(*[FadeOut(m) for m in self.mobjects])
    head = Text(title, font_size=40).to_edge(UP, buff=0.4)
    head.scale(min(1, (config.frame_width - 1) / head.width))
    body = VGroup(*items).arrange(DOWN, buff=0.4)
    if items:
        body.scale(min(1, (config.frame_width - 1) / body.width,
                       (config.frame_height - head.height - 1.4) / body.height))
        body.next_to(head, DOWN, buff=0.5)
    self.play(Write(head))
    for m in items:
        self.play(FadeIn(m))
    self.wait(wait)
    return body

Scene.slide = _slide

_text_init = Text.__init__
def _checked_text_init(self, text, *a, **k):
    if any(c in text for c in "$^\\") or "_{" in text:
        _note(f"note: Text({text[:50]!r}) shows LaTeX characters literally; use MathTex for math")
    _text_init(self, text, *a, **k)
Text.__init__ = _checked_text_init
