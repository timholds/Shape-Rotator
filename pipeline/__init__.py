"""Shape Rotator's video pipeline: a question in, a ManimCE explainer video out.

  planner (storyboard) -> scene authors in parallel (write, render, read the layout checker's
  report, revise) -> vision critic per scene (notes back to its author) -> assembler

Run `python -m pipeline --help`. Needs Claude API credentials (`ant auth login`, or set
ANTHROPIC_API_KEY) and the evals requirements (ManimCE 0.19, LaTeX, ffmpeg).
"""

from .config import PipelineConfig, RoleConfig
from .run import make_video

__all__ = ["PipelineConfig", "RoleConfig", "make_video"]
