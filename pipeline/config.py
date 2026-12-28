"""Settings for one run of the pipeline. Defaults are the production defaults."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields, replace

DEFAULT_MODEL = "claude-opus-5-6"
EFFORTS = ("low", "medium", "high", "xhigh", "max")
QUALITIES = ("low", "medium", "high")  # render_check's names: 480p15, 720p30, 1080p60


@dataclass(frozen=True)
class RoleConfig:
    """How one role (planner, scene author, critic) calls the model."""

    model: str = DEFAULT_MODEL
    effort: str = "high"
    max_tokens: int = 64000  # streamed, so no HTTP-timeout reason to keep it low

    def __post_init__(self) -> None:
        if self.effort not in EFFORTS:
            raise ValueError(f"effort must be one of {EFFORTS}, not {self.effort!r}")
        if not 1024 <= self.max_tokens <= 128000:
            raise ValueError(f"max_tokens must be in [1024, 128000], not {self.max_tokens}")


@dataclass(frozen=True)
class PipelineConfig:
    planner: RoleConfig = field(default_factory=RoleConfig)
    scene: RoleConfig = field(default_factory=RoleConfig)
    critic: RoleConfig = field(default_factory=RoleConfig)

    # The scene author's loop: write, render with the layout checker, revise from its text report.
    max_renders: int = 5               # renders per scene before the critic, render errors included
    max_turns: int = 16                # model turns per phase, a backstop for the render budget
    # The vision critic: it sees the final render's frames; its notes go back to the author.
    critic_rounds: int = 1             # rounds of critic notes the author gets
    renders_per_critic_round: int = 2  # renders the author may use to address one round of notes
    audit_final: bool = False          # critique the final render once more, recorded but not fed back
    max_critic_images: int = 24

    quality: str = "low"               # every render, the final one included
    crossfade_s: float = 0.5           # the assembler's crossfade between scenes; 0 cuts them end to end
    render_timeout_s: float = 600.0
    parallel_scenes: int = 3           # scene authors running at once (each renders on one CPU)

    max_cost_usd: float = 25.0         # estimated spend per job; no new call starts past it
    fallbacks: bool = True             # server-side refusal fallbacks (beta)
    eager_input_streaming: bool = True  # stream tool inputs (scene code) as they are generated

    def __post_init__(self) -> None:
        if self.quality not in QUALITIES:
            raise ValueError(f"quality must be one of {QUALITIES}, not {self.quality!r}")
        for name in ("max_renders", "max_turns", "parallel_scenes", "max_critic_images"):
            if getattr(self, name) < 1:
                raise ValueError(f"{name} must be at least 1")
        if self.max_cost_usd <= 0:
            raise ValueError("max_cost_usd must be positive")
        if not 0 <= self.crossfade_s <= 2:
            raise ValueError(f"crossfade_s must be in [0, 2], not {self.crossfade_s}")
        for name in ("critic_rounds", "renders_per_critic_round"):
            if getattr(self, name) < 0:
                raise ValueError(f"{name} must not be negative")

    def to_dict(self) -> dict:
        return asdict(self)

    def with_overrides(self, **overrides) -> PipelineConfig:
        """A copy with top-level fields replaced; role fields as e.g. scene_effort="medium"."""
        roles = {}
        role_fields = {f.name for f in fields(RoleConfig)}
        for role in ("planner", "scene", "critic"):
            # critic_rounds is a top-level field: only RoleConfig's own names count as role fields
            sub = {k.removeprefix(role + "_"): overrides.pop(k) for k in list(overrides)
                   if k.startswith(role + "_") and k.removeprefix(role + "_") in role_fields}
            if sub:
                roles[role] = replace(getattr(self, role), **sub)
        return replace(self, **roles, **overrides)
