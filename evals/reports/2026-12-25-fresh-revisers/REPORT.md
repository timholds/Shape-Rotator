# Fresh-reviser replication: the text arm was understated, the sheet's margin is smaller

**Question.** [The revision run](../2026-12-21-revision/REPORT.md) found that `render_check`'s text
report fixed only what it named (0 of 10 unflagged defects), while adding the contact sheet fixed
nearly all of the visible rest. But one session did every revision, after it had already graded the
baselines, and it was held to a discipline to compensate. Does the result hold when each revision
is done by a fresh subagent that has seen nothing but its own folder? Protocol and predictions were
committed before any reviser started: [PLAN.md](PLAN.md), `e4878ff`.

**Answer.** Partly. A fresh text-only reviser fixed **8 of the 12** unflagged defects, not 0. It got
them by reading the scene's code and working out its geometry with numpy, and that included both
mid-animation defects, which no keyframe shows. Adding the contact sheet fixed **11 of 12**, and it
avoided the text arm's one regression. So the sheet still helps, but by about 3 defects in 12, not
8 in 10. Most of the earlier gap came from the discipline imposed on the first run, not from the
evidence each arm had.

| | baseline | A′: report | B′: report + sheet | previous A (corrected) | previous B (corrected) |
|---|---|---|---|---|---|
| flagged defects (`render_check`) | 8 | **0** | **0** | 0 | 0 |
| unflagged defects fixed, of 12 | – | **8** | **11** | 0 | 7 + 1 partial |
| … of them mid-animation, of 2 | – | 2 | 2 | 0 | 0 |
| regressions | – | 1 | 0 | 1 | 1 (inherited) |
| layout score, mean of 5 (1–5, blind) | – | 4.0 | 4.6 | – | – |
| preferred in blind ranking | – | 0 | 3 (2 ties) | – | – |
| rubric (blind) | 23.5 / 24 | 24 / 24 | 24 / 24 | 24 / 24 | 24 / 24 |
| lines changed per scene (+/−) | – | +13…55 / −6…26 | +10…49 / −5…21 | 1 (8 in mse) | + 2–7 more |
| render attempts | – | 1 each | 1 each | 1 each | 1 each |

The 12 unflagged defects are the 10 known ones plus 2 baseline defects found during this grading
(*Errata*, below). "Previous" is the 2026-12-21 run re-scored against all 12. The fresh arms are
marked A′ and B′. On Cholesky, see *Grading consistency*: under the previous run's standard both
fresh arms are partial there, which gives 7 + 1 partial and 10 + 1 partial.

*Erratum, 2026-12-26* ([checker v2 validation](../2026-12-26-checker-v2/REPORT.md)):

- **A′ made no regression.** The L1 diamond's edge through `ŷ₁`, graded below as A′'s
  regression, is in the baseline too, and in both 2026-12-21 arms. The crops at 55.5 and 58.5 s
  show the same crossing. The note in `run.yaml` ("in the baseline it meets the x-axis away from
  the label") is wrong.
- **Two more baseline defects were missed:** the hilbert `p` label on C's edge, and a v-grid line
  through `v₂`.
- **Against all 15, the counts are:**
  - A′ fixed 9 (+ the `p` label);
  - B′ fixed 13 (+ the `p` label, + the L1 diamond);
  - neither fixed the `v₂` line.
- **What changes in this report:**
  - The sheet did not "avoid the text arm's one regression". It fixed one more baseline defect.
  - The prediction "regressions across the 5 A′ revisions ≥ 1" failed: there were 0.
  - Finding 3 is left with the 2026-12-21 A regression (the hilbert caption flush on the
    condition) as its only evidence.

## Results

Produced by `python evals/summarize_run.py evals/runs/2026-12-25-fresh-revisers`. The evidence for
each grade is in `run.yaml`, and the blind grades by label are in `blind/grades_blind.yaml`.

| prompt | attempts | video (s) | render (s) | text off-frame | text overlap | video with a flagged defect | defects not flagged | rubric |
|---|---|---|---|---|---|---|---|---|
| cholesky_psd · baseline | - | 68 | 27 | 0 | 1 | 4% | 1 | 4 / 4 |
| cholesky_psd · report | 1 | 68 | 33 | 0 | 0 | 0% | 0 | 4 / 4 |
| cholesky_psd · report_sheet | 1 | 68 | 29 | 0 | 0 | 0% | 0 | 4 / 4 |
| gradient_sharpness · baseline | - | 50 | 15 | 2 | 0 | 52% | 2 | 5 / 5 |
| gradient_sharpness · report | 1 | 50 | 19 | 0 | 0 | 0% | 1 | 5 / 5 |
| gradient_sharpness · report_sheet | 1 | 50 | 17 | 0 | 0 | 0% | 0 | 5 / 5 |
| hilbert_projection_theorem · baseline | - | 45 | 25 | 1 | 0 | 5% | 3 | 5 / 5 |
| hilbert_projection_theorem · report | 1 | 45 | 27 | 0 | 0 | 0% | 0 | 5 / 5 |
| hilbert_projection_theorem · report_sheet | 1 | 45 | 28 | 0 | 0 | 0% | 0 | 5 / 5 |
| diagonalizable · baseline | - | 65 | 28 | 1 | 0 | 8% | 1 | 4.5 / 5 |
| diagonalizable · report | 1 | 65 | 29 | 0 | 0 | 0% | 0 | 5 / 5 |
| diagonalizable · report_sheet | 1 | 65 | 31 | 0 | 0 | 0% | 0 | 5 / 5 |
| mse_vs_mae · baseline | - | 77 | 32 | 4 | 0 | 25% | 5 | 5 / 5 |
| mse_vs_mae · report | 1 | 77 | 40 | 0 | 0 | 0% | 4 | 5 / 5 |
| mse_vs_mae · report_sheet | 1 | 77 | 42 | 0 | 0 | 0% | 1 | 5 / 5 |

All 10 revisions render on the first attempt, with 0 findings. They keep every on-screen string and
the same number of `play`/`wait`/`show`/`hide`/`transform` calls (an AST comparison against the
baseline), so content and pacing are unchanged.

### Each unflagged defect

The "evidence" column gives what the reviser's `edits.md` cites for the fix.

| defect | in the sheet? | A′ | B′ | evidence A′ / B′ | prev. A | prev. B |
|---|---|---|---|---|---|---|
| cholesky: grid over the title and captions | yes | fixed¹ | fixed¹ | both: the `VGroup` passed to `ApplyMatrix`/`Rotate` gets re-added on top (read in manim's `scene.py`) / + cells 6–11 | present | partial |
| sharpness: `λ_min` label on the arrow and contour | yes | present | fixed | – / cells 9–12, numpy clearance | present | fixed |
| sharpness: closing caption over the contours (*found 12-25*) | yes | fixed | fixed | code: old axes reach y = −3.7 / cell 27 | present | present |
| hilbert: ball and supporting line over the title | yes | fixed | fixed | code: ball top = X0.y + dist / cells 5–6 | present | fixed |
| hilbert: x teleports when its updaters attach | **no** | fixed | fixed | code: `x_now(0) ≠ X0` / cell 12 + code | present | present |
| hilbert: x leaves the frame mid-move | **no** | fixed | fixed | code: −1.4 − 3.0 = −4.4 / code | present | present |
| diagonalizable: black wedges and bands around the grid | yes | fixed | fixed | numpy: frame-corner preimages / cells + numpy | present | fixed |
| mse: the shape's name lags the morph | yes | present | present | – / – | present | fixed |
| mse: gap in the p = 40 square | yes | present | fixed | – / cells 23–24; root cause `sin(TAU) = −2.4e−16`, and (−2.4e−16)^(2/40) ≈ 0.17 | present | fixed |
| mse: diamond and circle off the bottom | yes | fixed | fixed | code: balls reach data y = −1.5 / cells 28–35 | present | fixed |
| mse: final caption on the x-axis | yes | fixed | fixed | side effect of raising the axes / cell 37 | present | fixed |
| mse: L∞ square's edge through the `ŷ₁` label (*found 12-25*) | yes | present | fixed | – / cells 28, 35: x-range widened to clear the label | present | present |
| **regression** mse: L1 diamond's edge through `ŷ₁` | – | **yes** | no | A′ shrank the axes without the label in view | – | – |
| **regression** hilbert: caption flush on the condition | – | no | no | both moved the caption well clear | yes | yes |

¹ Graded fixed blind. Under the previous run's standard this is partial: see *Grading consistency*.

### Predictions

| | prediction | outcome | |
|---|---|---|---|
| A′: flagged fixed | ≥ 7 / 8 | 8 / 8 | held |
| A′: unflagged fixed, of the 10 known | 0–3 | **7** (6 + 1 partial under the old standard) | **failed** |
| B′: flagged fixed | ≥ 7 / 8 | 8 / 8 | held |
| B′: sheet-visible unflagged fixed, of 8 | ≥ 5 | 7 (6 + 1 partial) | held |
| mid-animation defects fixed, of 2, either arm | 0–1 | **2 and 2** | **failed** |
| regressions across the 5 A′ revisions | ≥ 1 | 1 | held |

The plan's reading rules apply. A′ fixes "clearly more than 0", so the previous run understated the
text arm. B′ is not "clearly fewer than 7", so the sheet arm's result replicates. It did better
against the full 12 (11 vs 7 + 1 partial), and it missed the one defect the previous B fixed
(name lag).

## Findings

1. **Code reading is a strong critic in its own right, and the earlier run had switched it off.**
   A′ fixed 8 of 12 unflagged defects with no image. In nearly every case the reviser recomputed
   the scene's geometry from its constants: ball extents, orbit ranges, preimages of the frame
   corners under each transform, and label boxes from font metrics. Some wrote small numpy
   checks: diagonalizable A′'s `cover.py` tests whether the transformed grid covers the frame at
   every step of every transform. B′ revisers did the same (`geom.py`, `labels.py`,
   `check_hilbert.py`). This is how A′ fixed both mid-animation defects, which the previous run
   had put out of reach of any keyframe-based critic. The previous A fixed 0 because it was allowed to act only on what the report named.

2. **The sheet's margin is small collisions that the constants don't show.** B′'s three
   additional fixes are the `λ_min` label on the arrowhead, the p = 40 gap and the L∞ square
   through `ŷ₁`. In each, a stroke and a glyph or a path endpoint are within a few pixels. You
   find them by looking, or by computing text extents and stroke paths exactly. B′ also traced the
   gap to its numerical cause, which it could not have done from the image alone.

3. **Blind geometry moves still break things.** A′'s one regression came from shrinking the mse
   axes, which moved the diamond's edge onto the `ŷ₁` label. It repeats the previous run's A
   regression, made by a move done blind. B′ made comparable moves but checked the label against
   the shapes in the sheet, and widened the x-range to clear it.

4. **Fresh revisers make larger edits without losing reliability.** Edits ran to 15–81 added + removed
   lines, against 1–8 before. All 10 rendered on the first attempt with 0 findings, and every
   string and beat was kept. Of the 10 `edits.md` files, one claim was false. B′ on diagonalizable
   said the `v₁`/`v₂` labels faded in at the origin and then jumped. In every version, the frames
   at 12.8–13.6 s show them fading in at the arrow tips. The edit (`call_updater=True`) is harmless,
   but a reviser's claims still need a render to confirm them.

5. **The one defect both arms left is semantic.** The shape's name lags the morph ("diamond" under
   the circle) in an end-of-play keyframe. Both B′ and A′ missed it. To see it, the reviser must
   know what each beat is meant to show, not only where things are.

## For the architecture

- **Let scene agents compute, not just read.** The largest gain in this run came from revisers
  that checked their layout numerically. Give scene agents a numpy sandbox and the checker's
  geometry API as a matter of course.
- **Checker v2 should do the geometry the revisers re-derived by hand.** It has the real
  mobject geometry, so it doesn't have to re-derive it from constants. Classified by which check
  would catch each defect *in principle* (not yet tested):

  | check | defects it covers here |
  |---|---|
  | a stroke crosses a text box. For a text with an opaque backing, flag only strokes drawn above it | cholesky grid, `λ_min` arrow, sharpness caption, hilbert ball/title, mse caption/axis, L∞/`ŷ₁`, A′'s diamond/`ŷ₁` regression (7) |
  | any non-background mobject off-frame, at frames sampled between keyframes | mse shapes off the bottom, hilbert x leaving the frame (2) |
  | a persistent mobject moves between the end of one play and the start of the next | hilbert teleport (1) |
  | minimum gap between text boxes | previous run's hilbert regression (1) |
  | a transformed background plane covers the frame | diagonalizable grid (1) |
  | (vision critic, with the beat's intent) | name lag, p = 40 gap (2) |

  On this set, the deterministic checks would cover 12 of the 14 defects plus regressions, and leave
  2 for a vision critic.
- **Keep the vision critic, as the second gate.** It is worth about 3 of 12 defects here, and it
  prevented the only regression. Give it each beat's intent: its one miss was semantic.
- **Re-render after every revision.** A reviser's claims were right 9 times in 10. That is good,
  but not good enough to ship without a render.
- **Give each agent a private scratch dir** (see *Isolation*).

## Isolation

Each audit was checked against the reviser's actual tool calls in its subagent transcript, not just
its own account. None broke the rules in substance:

- **Rendering and manim.** Nothing rendered, and nothing imported manim. Matches of `manim` and
  `render_check` turn up only in prose, in the scene file itself, and in one checker that removes
  `from manim import *` before running the scene's numpy header.
- **Files read.** Each reviser read its own folder, manim's installed source, and only scratch
  files it had made itself, such as crops of its own contact sheet and numpy scripts.
- **Deviations from the letter of the plan, none with new information:**
  - `git diff`/`git status` on the reviser's own `scene.py` (4 cells); the committed version is
    the baseline copy it already had;
  - listing the venv's `bin/` to find Pillow (2 cells);
  - writing scratch files outside its folder: crops and numpy scripts (6 cells).
- **The shared scratchpad, the real risk.** All 10 revisers wrote to it. It also held my earlier
  analysis files, including zoomed crops of baseline defects and a film strip of the Hilbert
  baseline. That film strip shows the two mid-animation defects both Hilbert revisers fixed.
  - Hilbert B′ printed a directory listing that included those files' names, `hilbert_zoom.png`
    among them. It opened none of them. Its only image reads were its own `cell5.png` and
    `cell10.png`. Its motion fixes cite its own sheet's cell 12 and the code (`3.0·sin(t) − 1.4`).
  - Two revisers wrote the same script path (`scratchpad/crop.py`). The second write came after
    the first reviser had run its copy. No image names collided.
  - Next time, give each agent its own scratch directory.

## Grading consistency

The previous run graded its B partial on Cholesky. Its text was above the grid, but the white axis
still showed through the 85%-opaque backing. Both fresh revisions fix it the same way, by keeping
the plane at the back. At 8× zoom they look identical to that previous B (the axis is dimmed
behind "factorization" at 19 s). The blind grade called this fixed, and the grades stay
as committed. Under the previous standard, both fresh arms are partial. The comparison between arms
is the same either way. Across runs, the like-for-like numbers are 7 + 1 partial (A′) and
10 + 1 partial (B′) of 12, against 0 and 7 + 1 partial.

## Limitations

- **n = 1 per cell, 5 prompts.** Within each prompt, B′ is never worse than A′ on defects. It is
  better on 2 (gradient: 1 vs 0 remaining; mse: 4 vs 1) and tied on 3. The direction is consistent,
  but the sample is too small for significance.
- **Grader.** Claude graded, which is the same model family as the revisers. The grading was blind
  to arm, not to the fact that both videos were revisions. It is the third look at these baselines.
- **The defect list is still growing.** Two baseline defects turned up on this third look. Both
  were found where a revision changed the frame, and `compare_strip` shows only changed rows. So
  defects that neither arm touched are less likely to be found, and the "remaining" counts are lower
  bounds.
- **Deviations from the plan:**
  - the labels were X/Y, not P/Q;
  - the grading images also included full-resolution crops, applied to both labels;
  - the full film strips were built, but grading went mainly by the compare pages.
- 480p, one revision pass.

## Errata to earlier runs

Both found-today defects are present in the baseline and in both arms of the revision run. The
frames checked were 49 s (sharpness) and 71 s (mse, at 4× zoom).

- **2026-12-20 baseline:** 12 unflagged defects, not 10.
- **2026-12-21 revision:** A fixed 0 of 12. B fixed 7 + 1 partial of 12, and 7 + 1 partial of the
  10 that are visible in the sheet. Its "nearly everything visible" holds less well than stated.

Both reports carry a matching erratum. Their `run.yaml` files are unchanged, so their tables still
match what they say.

## Blind grading (Tim)

`blind/` holds each prompt's two revisions as X and Y, along with `GRADING.md` and a `grades.yaml`
template. The videos are git-ignored. To rebuild them, run the render commands below, then
`python evals/blind_packet.py evals/runs/2026-12-25-fresh-revisers --arms report report_sheet --seed 0`.
The key is in `blind/key.json`, sha256
`04909acb7ae32a7b13b4f8f919b8499257654b18e4a24f65da89a209642a465d`. It was committed before
grading. Claude's grades are in `blind/grades_blind.yaml`.

## Reproduce

```bash
python -m pytest evals/tests -q
R=evals/runs/2026-12-25-fresh-revisers
for p in cholesky_psd gradient_sharpness hilbert_projection_theorem diagonalizable mse_vs_mae; do
  for a in report report_sheet; do python evals/render_check.py $R/$p/$a/scene.py --out $R/$p/$a/render; done
done
python evals/summarize_run.py $R
# grading pages: versions against the baseline render, where they differ
python evals/compare_strip.py evals/runs/2026-12-21-revision/<prompt>/baseline/render/<Scene>/<Scene>.mp4 \
  $R/blind/<prompt>/X.mp4 $R/blind/<prompt>/Y.mp4 --labels X Y --out $R/blind/<prompt>/compare
```
