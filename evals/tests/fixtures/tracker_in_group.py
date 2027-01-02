"""A ValueTracker inside a Group the scene holds: render_check must not raise on it.

AnimationGroup(tracker.animate..., ReplacementTransform(a, b)) puts Group(tracker, b) into scene.mobjects
for the length of the play. A FadeIn in its place would not: introducers are added on their own.
Found in the e2e run (evals/reports/2026-12-26-e2e-pipeline, bayes_medical_test Part4, render 1).
"""

from manim import (
    DOWN,
    AnimationGroup,
    Dot,
    ReplacementTransform,
    Scene,
    Text,
    ValueTracker,
)


class TrackerInGroup(Scene):
    def construct(self):
        t = ValueTracker(0.0)
        dot = Dot([0, 1, 0]).add_updater(lambda m: m.move_to([t.get_value(), 1, 0]))
        old = Text("value 0", font_size=30).to_edge(DOWN)
        self.add(dot, old)
        new = Text("value 2", font_size=30).to_edge(DOWN)
        self.play(AnimationGroup(t.animate(run_time=1.0).set_value(2.0), ReplacementTransform(old, new), lag_ratio=0.5))
        self.wait(0.5)
