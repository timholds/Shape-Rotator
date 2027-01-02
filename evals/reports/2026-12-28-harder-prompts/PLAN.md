# The pipeline on six harder prompts (pre-registered)

Written and committed before the pipeline was run on any of these prompts.

## Why

The [first end-to-end run](../2026-12-26-e2e-pipeline/REPORT.md) scored 30 of 30 on its rubric, so it cannot show
whether a change helps or hurts. Its prompts asked for one concept each, with numbers a frame can show, in 2D. This
set is harder on purpose. Each prompt aims at a weakness the first run could not test:

| prompt | what makes it hard |
|---|---|
| `svd_unit_circle` | a transform built from three steps that must compose exactly, on a non-symmetric matrix |
| `backprop_numbers` | a dense diagram of numbers that must all agree with each other |
| `wagon_wheel_aliasing` | a real-world question the planner must turn into the right mathematics, spokes included |
| `pendulum_amplitude` | motion that must come from integrating an equation, not from a sine curve |
| `gradient_steepest_3d` | a 3D scene: camera, surface, text fixed in the frame, and render_check on 3D |
| `pagerank_small_web` | a graph of arrows that must not cross labels or nodes, and an iteration with numbers |

The rubric is stricter too: six items per prompt (36 in all), and an item that shows a number is met only if the
number is right.

This is also the first run with the changes made after the first one:
- every scene ends on its `hands_off` picture, and the scenes are joined with a 0.5 s crossfade (c76b1d7);
- the render tool says when a scene's last frame is empty;
- render_check no longer crashes on a ValueTracker in a group (db72b7a), and reports small labels that run into
  each other side by side (4625297).

## What runs

- **Code:** `pipeline/` and `evals/render_check.py` as in the commit that adds this plan. They are the same as at
  4625297. This plan changes no code.
- **Configuration:** the defaults plus `audit_final=true`, as in the first run. Every role is configured for
  `claude-opus-5-6` at effort high, with adaptive thinking. Each author gets 5 renders, there is 1 critic round, renders
  are at 480p15, and 3 scene authors run at once.
- **Prompts** and rubrics are in `prompts.yaml`. `reference.py` computes the values the grading checks against; its
  printed examples are quoted in the rubric.
- **Stand-ins answer the model calls**, exactly as in the first run. The API cannot be reached from this cloud session.
  [`../2026-12-26-e2e-pipeline/DEVIATION.md`](../2026-12-26-e2e-pipeline/DEVIATION.md) describes the method and how it
  differs from an API run. In short:
  - the pipeline runs unchanged, and only its Anthropic client is replaced. `standin/bridge.py` is the first run's,
    copied unchanged except one docstring line;
  - each model call is answered by a general-purpose subagent starting from an empty context;
  - the orchestrator sends them only the fixed messages in
    [`../2026-12-26-e2e-pipeline/standin/PROMPTS.md`](../2026-12-26-e2e-pipeline/standin/PROMPTS.md), and edits no
    message or reply;
  - their tool calls are audited against those rules with the first run's `standin/audit_isolation.py`.
- **Order:** `svd_unit_circle`, `pendulum_amplitude` and `gradient_steepest_3d` first, three jobs at a time, then the
  other three. Each job is run with `python evals/runs/2026-12-28-harder-prompts/standin/bridge.py run <id>`.

**Deviations** are reported as such: any change to `pipeline/` or `render_check.py` before the run ends, any change to
the configuration, and any rerun of a job. A job that dies partway (a crash, or a stand-in that cannot be resumed) may
be resumed with the same command, which reuses its storyboard and finished scenes; that is reported. A finished job is
never rerun for a better result.

## Measures

Everything the first run measured, by the same means
([PLAN.md](../2026-12-26-e2e-pipeline/PLAN.md#measures)):
- the automatic measures from `../2026-12-26-e2e-pipeline/summarize.py`;
- the graded ones from the frames made by `../2026-12-26-e2e-pipeline/grading/sheets.py`.

The grading is not blind. The rubric now has 36 items, and an item that shows a number is met only if the number is
right. Cost is again not measured; the stand-ins' tokens are recorded as a rough proxy.

Added for this run:
1. **Content errors, recomputed.** Every number on screen is recomputed with `reference.py` from the scene's own
   constants: the matrix, network, rates, function or graph. For the pendulum, `scene.py` is read to see whether the
   motion comes from the full equation.
2. **What the critic catches.** For each content error, whether any critique (round 1 or the audit) named it.
3. **Endings.** The share of final scenes whose last frame is empty (`final_ends_empty`), against 17 of 24 in the
   first run.
4. **render_check on 3D.** Checker errors on `gradient_steepest_3d`, and each of its v2 findings judged from the frame
   as real, minor or false.

## Predictions

| measure | prediction | falsified if |
|---|---|---|
| jobs ok, of 6 | 6 | ≤ 4 |
| scenes ok | ≥ 90% | < 80% |
| first render of a scene succeeds | 60–95% (first run: 100%) | – |
| 0 v2 findings at the final render | ≥ 85% of scenes | < 70% |
| round-1 critique has a blocker or major issue | 30–70% of scenes (first run: 21%) | – |
| round-1 blocker/major issues that are real | ≥ 70% | < 50% |
| real round-1 blocker/major issues fixed in the final render | ≥ 70% | < 50% |
| rubric score, of 36 | 26–33 (72–92%) | ≥ 34.5 (96%): the set is not harder; or < 21.6 (60%) |
| content errors, across 6 videos | 3–10 | ≥ 15 |
| content errors no critique named | ≥ 50% of them | – |
| layout score, median | ≥ 4 | ≤ 3 |
| final scenes that end on an empty frame | ≤ 10% | > 25% |
| checker errors on the 3D job | 0 | – |

**Where I expect trouble:**
- `pendulum_amplitude`: an animation that moves both pendulums as sine curves with stretched periods, or periods
  quoted from the small-angle series (1 + θ²/16) where it is wrong by more than 1%.
- `pagerank_small_web`: arrows that cross labels or each other. render_check does not check shape on shape, so only
  the critic can catch it.
- `gradient_steepest_3d`: the slowest renders, and the most likely to give checker errors or false v2 findings, since
  text fixed in a 3D frame is the case render_check was least tested on.
- `backprop_numbers`: a value that does not follow from the ones before it, or a crowded diagram.
- `wagon_wheel_aliasing`: the spokes. A one-spoke explanation is the easy answer, and real wheels have spokes.
- Overall: the content errors I expect are numbers the critic cannot check from a 480p frame. That is why the critic
  is predicted to miss most of them.
