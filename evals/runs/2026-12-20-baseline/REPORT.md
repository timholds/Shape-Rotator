# Baseline: frontier model + render-retry loop, nothing else

**Question.** With no retrieval, no planner and no fine-tuning, how far does a frontier model plus a
render → traceback → fix loop get on the benchmark? And where is the remaining gap: API
knowledge, layout, or teaching?

**Answer.** API knowledge is not the bottleneck, and neither, on these five prompts, is content.
**Layout is.** Every video rendered, four of five on the first try, and every rubric item but one
was met. Yet every video shows a flagged layout defect for between 4% and 52% of its running
time, and another 9 defects went unflagged by the checker.

## Protocol

- **Prompts:** the five runnable entries in `evals/benchmark.yaml`. `learning_rate_warmup` needs a
  paper that is not in the repo.
- **Rubrics:** Tim wrote the Cholesky rubric. Claude wrote the other four and committed them
  (`cf717e2`) before generating any scene. They are marked `rubric_status: proposed`.
- **Generator:** Claude, in the same Claude Code session that built the harness, standing in for the
  pipeline's model. One pass per prompt from the prompt text alone, without reading manim's source
  or docs.
- **Loop:** `evals/render_check.py` at 480p15. A render error is fixed from its traceback only, at
  most 3 attempts. Layout problems are not fixed: they are what is being measured.
- **Grading:** Claude graded keyframes (and the video where a keyframe was ambiguous) against the
  rubric: met 1, partial ½, missed 0.
- **Comparison:** the 2025 reference scenes named in the benchmark, through the same harness.

## Results

Produced by `python evals/summarize_run.py evals/runs/2026-12-20-baseline`. Per-prompt evidence for
every grade is in `run.yaml`.

| prompt | attempts | video (s) | render (s) | text off-frame | text overlap | video with a flagged defect | defects not flagged | rubric |
|---|---|---|---|---|---|---|---|---|
| cholesky_psd | 1 | 68 | 38 | 0 | 1 | 4% | 1 | 4 / 4 |
| gradient_sharpness | 1 | 50 | 17 | 2 | 0 | 52% | 1 | 5 / 5 |
| hilbert_projection_theorem | 1 | 45 | 42 | 1 | 0 | 5% | 3 | 5 / 5 |
| diagonalizable | 3 | 65 | 25 | 1 | 0 | 8% | 1 | 4.5 / 5 |
| mse_vs_mae | 1 | 77 | 40 | 4 | 0 | 25% | 3 | 5 / 5 |

2025 reference scenes:

| prompt | video (s) | text off-frame | text overlap | video with a flagged defect | defects not flagged | rubric |
|---|---|---|---|---|---|---|
| hilbert_projection_theorem | 18 | 0 | 0 | 0% | 1 | 1.5 / 5 |
| gradient_sharpness | 13 | 0 | 0 | 0% | 1 | 1.5 / 5 |
| learning_rate_warmup | 18 | 0 | 1 | 94% | 1 | n/a |

"Render (s)" is wall time on 4 CPU cores, including LaTeX compiles and 2–10% checking overhead
(about 1–2 s a scene).
"Video with a flagged defect" counts each end-of-play state until the next keyframe, so it is
approximate at keyframe resolution.

Contact sheets (keyframe grids, flagged text boxed in red):
[cholesky](cholesky_psd/render/CholeskyUniqueness/contact_sheet.png) ·
[sharpness](gradient_sharpness/render/GradientSharpness/contact_sheet.png) ·
[hilbert](hilbert_projection_theorem/render/HilbertProjection/contact_sheet.png) ·
[diagonalizable](diagonalizable/render/Diagonalizable/contact_sheet.png) ·
[mse vs mae](mse_vs_mae/render/NormsOfResiduals/contact_sheet.png) ·
2025: [hilbert](reference_2025/hilbert_projection_theorem/HilbertProjection/contact_sheet.png),
[sharpness](reference_2025/gradient_sharpness/LossLandscapeSharpness/contact_sheet.png),
[warmup](reference_2025/learning_rate_warmup/WarmupVisualization/contact_sheet.png)

## Findings

1. **Rendering is close to solved.** 4/5 rendered on the first attempt, and 5/5 within three. The
   one failure was a trap specific to `LinearTransformationScene`: two opaque `ValueError`s in
   `Transform` interpolation, gone once the scene moved to a plain `Scene` that transforms only the
   grid and vectors. Nothing here argues for an API corpus or fine-tuning.

2. **Content was strong, but discount it.** 23.5 / 24 rubric items, against 3 / 10 for the 2025
   references. Every number in the new videos was chosen to show the idea: p lands inside an edge,
   c² = det A / a₁₁ = 2, η·λ_max = 0.5 / 1.8 / 2.1, ‖r‖₃₀ = 0.808 against max |rᵢ| = 0.807. One
   qualitative claim ("the outlier barely moves L1, pulls L2") was checked numerically: the fitted
   price at the outlier moves by 0.14, 0.82 and 0.97 for L1, L2 and L∞. **But the same model wrote
   four of the rubrics, the scenes and the grades.** Read this as an upper bound until Tim grades
   the videos.

3. **Layout is the gap.** The defects are mundane and cheap to fix once seen:
   - the key equation clipped at the frame edge (sharpness, diagonalisation: the punchline both times)
   - axis labels off the frame
   - captions colliding
   - transformed grids drawn over titles (manim moves animated mobjects to the front)
   - an object leaving the frame mid-animation
   - a label that lags the shape it names

   A model that saw the contact sheet would fix most of them in one pass. That is the next
   experiment.

4. **The 2025 reference scenes are clean and wrong.** No flagged defects in two of them, yet the
   Hilbert reference projects onto the origin, which is also the segment's endpoint, and draws its
   "orthogonal" line 45° off. A layout checker would never catch this; a rubric grader does.

## What render_check v1 misses

It checks text against the frame and against other text, at the end of each play. The 9 unflagged
defects fall into four gaps:

1. **Graphics over text (3 of 9):** grids, circles and lines drawn across captions and labels.
   This needs draw order (z-index plus manim's move-to-front on animation) as well as boxes.
2. **Mid-animation states (3):** x leaving the frame halfway through a move, x teleporting when its
   updaters attach, a label lagging a morph. Fix by sampling every k-th frame, not only play ends.
3. **Non-text off-frame (2):** a grid that no longer fills the frame after a rotation; balls that
   spill off the bottom.
4. **Drawing artifacts (1):** the p = 40 square with a gap in one edge. Only a vision-model critic
   over the contact sheet, told the beat's intent, would catch this kind of thing, along with
   anything semantic.

*Erratum, 2026-12-21* ([revision run](../2026-12-21-revision/REPORT.md)): "the shape's name lags
the morph" shows in an end-of-play keyframe, so it is a stale label, not a mid-animation defect.
Mid-animation defects are 2, not 3. Also missed here: the mse final caption sits on the x-axis,
which makes 10 unflagged defects, not 9.

*Erratum, 2026-12-25* ([fresh-reviser run](../2026-12-25-fresh-revisers/REPORT.md)): two more
unflagged defects were missed here. The sharpness closing caption is drawn over the outer contours
and the y-axis (47–50 s). The mse L∞ square's right edge runs through the `ŷ₁` axis label
(69–72 s). Both are text crossed by a stroke, which raises the unflagged count from 10 to 12.

*Erratum, 2026-12-26* ([checker v2 validation](../2026-12-26-checker-v2/REPORT.md)): render_check v2 found three more
unflagged baseline defects, all of them strokes through labels:

- hilbert: the `p` label sits on C's edge, the supporting line and the inflating ball;
- diagonalizable: a v-grid line runs through the `v₂` label;
- mse: the L1 diamond's edge runs through `ŷ₁` (55–59 s).

That raises the unflagged count from 12 to 15.

## Harness notes

- **ManimCE 0.19 hangs on errors raised inside a `play`.** Its frame-writer thread is left waiting,
  and the stock `manim` CLI never exits (confirmed: killed after 300 s). `render_check` now ends
  the child with `os._exit` once its reports are written (`a5033ca`). Any pipeline that runs
  manim needs the same guard, or every mid-animation error costs the full timeout.
- Text descriptions use `Text.original_text`, because `Text.text` has its whitespace stripped.
- Duplicate keyframes are detected by the share of changed pixels, not the mean difference: a
  small label in a mostly empty frame barely moves the mean.

## Limitations

- n = 5, one sample per prompt, one grader with a conflict of interest.
- The generator was an interactive session, not an API call. Generation latency and cost were not
  measured.
- 480p15 only. No narration. No human preference data.

## Next experiment

Close the visual loop and measure the effect. Revise each baseline scene once using (a) the
render_check report, then (b) the report plus the contact sheet, then re-render. Compare
flagged-defect share, unflagged defects and rubric score, with Tim grading blind to which version
is which. That separates what the deterministic checker buys from what a vision critic buys,
which is the open question for build steps 2 and 4.

## Reproduce

```bash
pip install -r evals/requirements.txt   # plus LaTeX, cairo and pango; see evals/render_check.py
python -m pytest evals/tests -q
python evals/render_check.py evals/runs/2026-12-20-baseline/<prompt>/scene.py --out /tmp/<prompt>
python evals/summarize_run.py evals/runs/2026-12-20-baseline
```
