# Revision experiment: what does each kind of feedback buy? (pre-registered)

Written and committed before any revised scene was rendered.

## Question

The baseline (`../2026-12-20-baseline`) rendered all five scenes but left layout defects in
every one: 8 flagged by `render_check`, 9 more that it missed. Give the generator one revision
pass with:

- **A, `report`:** the scene plus `render_check`'s text feedback (`<prompt>/baseline/feedback.txt`)
- **B, `report_sheet`:** the same, plus the contact sheet (`<prompt>/baseline/render/*/contact_sheet.png`)

How many defects does each arm remove, and what does it break? A is what a deterministic checker
buys. B − A is what a vision critic buys, which is the open question for the pipeline's build
steps 2 and 4.

## Change to the checker before the experiment

The baseline report said *what* was wrong but not *where*: "t=24.47s: Tex(...) extends past the
frame". That is a weak arm A for reasons that take a few lines to fix, so `render_check` now names
the scene-file line of the `play` or `wait` (through helpers: `construct:22 > two_dimensions:94`),
the edge crossed and by how much, and where two texts overlap. The baseline was re-rendered with
this version into `<prompt>/baseline/render`: identical findings, now with locations. All three
arms are measured with this version.

## Protocol

- **Reviser:** Claude, in the session that ran the baseline. That is a contamination this design
  cannot remove: the reviser has seen the baseline videos and wrote the list of defects the checker
  missed. Mitigations:
  1. every edit cites evidence its arm is given: a `feedback.txt` line for A, or a contact-sheet
     cell for B;
  2. B is nested: B = A + edits that cite the sheet, so B − A is exactly the sheet's
     contribution;
  3. both edit lists are below, committed before rendering;
  4. Tim grades the three versions of each prompt blind.

  A clean replication needs fresh-context revisers (an API pipeline, or subagents).
- **One pass.** Edits fix layout only. No new beats, no changed mathematics. After rendering, the
  only allowed fixes are for render errors, from the traceback alone (at most 3 attempts). Layout
  problems in the revision are results, not things to fix.
- **Rendering:** `render_check` at 480p15, as in the baseline.

## Edit plans

### cholesky_psd

| arm | evidence | edit |
|---|---|---|
| A | `text_overlap` at singular_contrast:161, around (3.9, −3.6): the check `R^T R = A' for every one` under the summary | Move the unit-circle demo up: `center` y −1.2 → −0.2. The check then spans y ≈ [−3.0, −2.6], above the summary (top ≈ −3.25). The column label stays below the header note, by ≈ 0.17. |
| B | sheet #6–#11: the transformed grid and its axis are drawn across the title, the matrix and the captions (ApplyMatrix and Rotate bring the grid to the front) | Keep the title, `info` and every caption in the foreground: `add_foreground_mobjects` before the grid moves. |

### gradient_sharpness

| arm | evidence | edit |
|---|---|---|
| A | `text_offframe` ×2 at two_dimensions:94: the right edge by 0.41 and 0.04 (the `update` lines) | `update` is centred under the narrower `side`. Pin it to the right edge: `.next_to(side, DOWN, buff=0.6).to_edge(RIGHT, buff=0.3)`. |
| B | sheet #9–#12: `λ_min = 1` sits on the green arrow's tip and crosses the outer contour | Place the label just outside the outer contour along v_min, `next_to(to_scene(3.6 v_min), RIGHT)`. 3.6 is past the contour's 3.54 and level with its rightmost point. |

### hilbert_projection_theorem

| arm | evidence | edit |
|---|---|---|
| A | `text_offframe` at construct:79: the right edge by 1.23 ("never less than 90°") | It is centred under the narrower angle readout. Right-align it: `next_to(angle_value, DOWN, buff=0.2, aligned_edge=RIGHT)`. It moves only horizontally, so the bottom caption, which it does not overlap now, stays clear. |
| B | sheet #5, #6: the inflating ball crosses the title and the statement. #8–#10: the supporting line runs up through the statement. | Give the title and statement background rectangles and keep them in the foreground. |

### diagonalizable

| arm | evidence | edit |
|---|---|---|
| A | `text_offframe` at construct:101 > show:23: the right edge by 0.45 (`D = B A B^{-1} = …`) | It is centred under the narrower `A` label at the corner. Right-align it: `next_to(a_label, DOWN, buff=0.3, aligned_edge=RIGHT)`. |
| B | sheet #2, #3, #10, #11, #17, #18, #26–#30: the transformed grid leaves black wedges. #35: black bands after the quarter turn. | Make the moving plane 40 × 40 units. A's smallest singular value is ≈ 0.48, so its image still covers the frame's 8.2 half-diagonal. |

### mse_vs_mae

| arm | evidence | edit |
|---|---|---|
| A | regression:47: the x label is past the bottom by 0.22, the y label past the left by 0.12 | Axes `to_edge(LEFT, 0.8)` and `to_edge(DOWN, 0.8)` (were 0.6, 0.5). Label buffs 0.4 → 0.25. Both labels end ≈ 0.23 inside. |
| A | regression:65: `r = (…)` is past the right edge by 0.86 | Axes `x_length` 6.5 → 5.6. `side` buff 0.6 → 0.4. `r` font 30 → 28. It ends ≈ 0.5 inside. |
| A | regression:80: the outlier note is past the right edge by 1.13 | Font 28 → 26, buff 0.4 → 0.3, on top of the shifts above. It ends ≈ 0.25 inside. |
| B | sheet #20–#23: the name lags the shape: "diamond" under the circle, "circle" under the square | Fade the old name out during the morph and the new one in after it. |
| B | sheet #23, #24: the p = 40 square has a gap in its right edge | The curve does not close: `sin(TAU)` is ≈ −2e−16, and `|s|^(2/40)` turns that into −0.17. Round tiny cos and sin to 0, sample t over `[0, TAU]` inclusive, and turn smoothing off. |
| B | sheet #28, #29, #31, #32: the L1 diamond and L2 circle run off the bottom | Equal-unit axes at 4.75 (unit 0.95, was 1.1), raised to `to_edge(DOWN, 1.25)`. The diamond's lowest point is then ≈ −3.7, and the final caption sits below the axes rather than on them. |

## Predictions

Of the 9 baseline defects that `render_check` missed:

| defect | visible in the sheet? | A fixes | B fixes |
|---|---|---|---|
| cholesky: grid over title and captions | yes | no | yes |
| sharpness: `λ_min` label on arrow and contour | yes | no | yes |
| hilbert: ball and supporting line over title and statement | yes | no | yes |
| hilbert: x teleports when its updaters attach | no (mid-animation) | no | no |
| hilbert: x leaves the frame mid-animation | no (mid-animation) | no | no |
| diagonalizable: grid leaves black wedges | yes | no | yes |
| mse: name lags the morph | yes (end-of-play) | no | yes |
| mse: gap in the p = 40 square | yes | no | yes |
| mse: diamond and circle off the bottom | yes | no | yes |

- **A:** 0 of 9 unflagged defects fixed, all 8 flagged ones fixed.
- **B:** 7 of 9 unflagged fixed (the 2 mid-animation ones remain), and all 8 flagged ones.
- **Regressions:** both arms will have some, because the A-only moves are made without seeing the
  frame. They will be counted.

Correction to the baseline report: "name lags the morph" was filed as a mid-animation defect. It
shows in end-of-play keyframes (#21: "diamond" under a circle), so `render_check` v1's gaps are:
2 mid-animation, 3 graphics-over-text, 2 non-text off-frame, 1 drawing artifact and 1 stale label.

## Measures

1. **Flagged defects** (`render_check`, same version): count and share of video time. This is
   what arm A optimises against, so it is expected to drop. Read it as a check that the fixes
   landed, not as a quality score.
2. **Unflagged defects:** Claude inspects every arm the same way, the contact sheet plus a 1 fps
   frame strip of the whole video. It records each baseline defect as fixed or remaining, and
   every new defect as a regression.
3. **Rubric:** Claude's grades with evidence, then Tim's, blind. `blind/` holds each prompt's
   three videos under shuffled labels. The key is kept apart, and a grading sheet is provided.
