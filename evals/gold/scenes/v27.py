from manim import *

class CholeskyDecompositionExplanation(Scene):
    def construct(self):
        # Title slide
        title = MathTex(r"\text{Cholesky Decomposition: Why } A = R^T R \text{ is Unique}")
        self.slide("Introduction", title)

        # Explain positive definite matrix
        text1 = Text("A symmetric matrix A is positive definite if:")
        text2 = MathTex(r"x^T A x > 0 \quad \text{for all } x \neq 0")
        self.slide("Positive Definite Matrices", text1, text2)

        # Explain Cholesky decomposition
        text3 = MathTex(r"\text{Cholesky decomposition: } A = R^T R, \text{ where } R \text{ is upper triangular with positive diagonal.}")
        self.slide("Cholesky Decomposition", text3)

        # Illustrate uniqueness
        text4 = Text("Uniqueness comes from:")
        text5 = MathTex(r"\text{1. Positive diagonal entries in } R")
        text6 = MathTex(r"\text{2. Upper triangular structure")
        self.slide("Uniqueness Conditions", text4, text5, text6)

        # Geometric insight
        text7 = Text("Geometrically, R represents a rotation/scaling of space.")
        text8 = Text("The positive diagonals ensure a unique orientation.")
        self.slide("Geometric Intuition", text7, text8)

        # Final explanation
        conclusion = Text("Thus, for a positive definite matrix, R is uniquely determined.")
        self.slide("Conclusion", conclusion)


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
