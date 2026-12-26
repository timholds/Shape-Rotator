# Checker v2 validation: plan

Committed before render_check v2 runs on any graded scene. The checker is frozen at d29137d, and its
thresholds are the constants at the top of `evals/render_check.py`:

| constant | value | | constant | value |
|---|---|---|---|---|
| `MIN_CROSSING` | 0.03 | | `JUMP_UNITS` | 0.50 |
| `MIN_HIDDEN` | 0.10 | | `PLANE_UNCOVERED` | 0.01 |
| `MIN_TEXT_GAP` | 0.05 | | `PLANE_FILLS` | 0.005 |
| `MIN_SHARED_EDGE` | 0.30 | | `SAMPLES_PER_S` | 3 |
| `SHAPE_FRAME_TOL` | 0.05 | | `VISIBLE_OPACITY` | 0.05 |

If the checker changes before the report, the change is reported as a separate, labeled result,
next to the frozen one.

## Question

The replication report sorted the 14 graded defects and regressions by the deterministic check
that would catch each one *in principle*. This run tests that: does v2 flag those defects, how
many of its other findings are real defects, and what does it cost?

## Renders

There are 25 graded scene versions, each rendered with `python evals/render_check.py SCENE --out
evals/runs/2026-12-26-checker-v2/<prompt>/<version>/render` at the default low quality, two at a
time:

| version | scene file |
|---|---|
| `baseline` | `2026-12-20-baseline/<prompt>/scene.py` |
| `A` | `2026-12-21-revision/<prompt>/report/scene.py` |
| `B` | `2026-12-21-revision/<prompt>/report_sheet/scene.py` |
| `A2` | `2026-12-25-fresh-revisers/<prompt>/report/scene.py` |
| `B2` | `2026-12-25-fresh-revisers/<prompt>/report_sheet/scene.py` |

Held out: the three 2025 reference scenes in `scenes/` (`gradient_sharpness`,
`hilbert_projection_theorem`, `learning_rate_warmup`), rendered to `reference_2025/<name>/render`.
v2 was not designed from them and they were never graded, so they test precision only.

## Ground truth

The ground truth is the graded unflagged defects in each version's `run.yaml`, plus the two
2026-12-25 errata in the baseline and in both 2026-12-21 arms. That gives 37 defect instances:

| # | defect | check (in principle) | present in |
|---|---|---|---|
| D1 | cholesky: grid and axis drawn over the title, matrix and captions | stroke_text | baseline, A |
| D2 | sharpness: `λ_min` label on the arrow tip and the outer contour | stroke_text | baseline, A, A2 |
| D3 | sharpness: closing caption over the contours and the y-axis | stroke_text | baseline, A, B |
| D4 | hilbert: ball and supporting line across the title | stroke_text | baseline, A |
| D5 | hilbert: x teleports when its updaters attach | jump | baseline, A, B |
| D6 | hilbert: x leaves the frame mid-move | shape_offframe | baseline, A, B |
| D7 | hilbert: caption flush on the condition (regression) | text_gap | A, B |
| D8 | diagonalizable: black wedges and bands around the grid | plane_gap | baseline, A |
| D9 | mse: the shape's name lags the morph | none (vision) | baseline, A, A2, B2 |
| D10 | mse: gap in the p = 40 square | none (vision) | baseline, A, A2 |
| D11 | mse: diamond and circle off the bottom | shape_offframe | baseline, A |
| D12 | mse: final caption on the x-axis | stroke_text | baseline, A |
| D13 | mse: L∞ square's edge through `ŷ₁` | stroke_text | baseline, A, B, A2 |
| D14 | mse: L1 diamond's edge through `ŷ₁` (regression) | stroke_text | A2 |

- **In scope:** 29 instances, from D1–D8 and D11–D14.
- **Out of scope:** the 7 instances of D9 and D10, which are for the vision critic.
- **Scored separately:** B's partial cholesky defect, where the axis shows faintly through an
  85%-opaque backing. A2 and B2 look the same; they were graded fixed blind, and partial under the
  earlier standard. v2 should not flag any of these three. The grid is a NumberPlane drawn below
  the text, and v2 exempts a background grid under a backed text by design.

## Scoring

**Matching.** A finding matches a defect instance if all three hold:

- it is on the same render;
- it names an object the defect involves (by class and the line that made it, or by its text);
- its time span `[first_t, last_t]` overlaps the time span of the defect, ±1 s.

One instance can be matched by several findings, for example the hilbert dot and its label. It
still counts once for recall. Each matching finding counts as a true positive for precision.

**Review.** Every finding that matches no defect is reviewed against a 480p crop at its time and
place, with `crops/crop.py`. The crop is at ×2, and for crossings also at ×4. Each finding gets
one class:

- **new:** a real defect that the gradings missed. It must be visible in the crop and be of a
  kind the earlier gradings count:
  - text crossed or hidden by a stroke;
  - an object clipped by the frame, or leaving it;
  - a visible jump;
  - text lines that read as one block;
  - black where a grid should be.
- **minor:** visible but small, such as a crossing of 2 px or less, or a glyph that touches a
  line. Precision is reported with minor counted both ways.
- **false:** nothing visibly wrong, or an obviously deliberate design, such as a label placed on
  its own curve.

I do the matching and the review myself, not blind to version. The report lists every finding
with its class and the crop file, so each call can be checked.

**Measures:**

- **recall:** over the 29 in-scope instances, overall and per check;
- **precision:** over all v2 findings on the 25, and separately on the held-out 3, per check. A v2
  finding is one of a v2 kind, or a v1 kind found mid-play;
- **v1 parity:** whether the keyframe findings of the v1 kinds are the same, by kind and key, as
  in the committed v1 reports of the same scene files;
- **overhead:** `check_overhead_s / render_wall_s`, per render, against the v1 figures. v1's
  median is 6.6% and its maximum 16.1%;
- **checker errors:** `checker_errors`, for all 28 renders.

## Predictions

| | prediction | falsified if |
|---|---|---|
| recall, in scope | 26–29 of 29 | ≤ 23 |
| D9, D10 | not flagged (0 of 7) | any matched |
| partial cholesky (B, A2, B2) | not flagged | flagged as the grid over the text |
| precision, the 25 (minor counted as true) | 0.6–0.85 | < 0.5 |
| precision, held out | within 0.2 of the 25 | differs by > 0.3 |
| new defects found | ≥ 1 | 0 |
| v1 parity | identical in all 25 | any keyframe difference that is not render noise |
| overhead | median ≤ 20%, max ≤ 35% | median > 30% |
| checker errors | 0 | any |

The recall number is an implementation check, not an estimate for new scenes. These defects were
the design spec. The checks, and the fixtures in `tests/fixtures/geometry_cases.py`, were written
from their descriptions, by someone who had seen the scenes. Precision, especially on the held-out
scenes, is the more informative number.

## What follows from it

- **Recall ≥ 26 and precision ≥ 0.7:** v2 becomes the scene agent's first gate. The next
  experiment re-runs a fresh text-only arm with v2's report, to test whether it closes the gap to
  the sheet arm (8 vs 11 of 12).
- **Precision < 0.5:** on these scenes v2's findings would cost revisers more than they save.
  Before v2 is used in a loop, its thresholds are revisited on scenes other than these 28.
- **A check with recall 0:** its implementation is debugged against the instance it missed, and
  the fix is reported as a post-hoc result.
