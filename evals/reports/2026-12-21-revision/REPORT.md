# Revision: what a layout checker buys, and what a vision critic adds

**Question.** Give the baseline scenes one layout revision pass, with either (A) `render_check`'s
text report or (B) the report plus the contact sheet. How many defects does each remove, and what
does it break? Protocol, edit plans and predictions were committed before any revision was
rendered: [PLAN.md](PLAN.md), `94f7a3f`.

**Answer.** The text report fixed every defect it named, and nothing else. Adding the contact
sheet fixed nearly everything visible in it. What's left is motion between keyframes, and
collisions too close to count as overlaps.

| | baseline | A: report | B: report + sheet |
|---|---|---|---|
| flagged defects (`render_check`) | 8 | **0** | **0** |
| video time with a flagged defect | 4–52% | 0% | 0% |
| unflagged defects present | 10 | 10 + 1 regression | **2 + 1 partial + 1 regression** |
| rubric (Claude, not blind) | 23.5 / 24 | 24 / 24 | 24 / 24 |
| lines changed per scene | – | 1 (8 in mse) | + 2–7 more |
| extra render attempts | – | 0 | 0 |

## Results

Produced by `python evals/summarize_run.py evals/runs/2026-12-21-revision`. The evidence for each
grade and defect is in `run.yaml`.

| prompt | attempts | video (s) | render (s) | text off-frame | text overlap | video with a flagged defect | defects not flagged | rubric |
|---|---|---|---|---|---|---|---|---|
| cholesky_psd · baseline | - | 68 | 27 | 0 | 1 | 4% | 1 | 4 / 4 |
| cholesky_psd · report | 1 | 68 | 19 | 0 | 0 | 0% | 1 | 4 / 4 |
| cholesky_psd · report_sheet | 1 | 68 | 30 | 0 | 0 | 0% | 1 | 4 / 4 |
| gradient_sharpness · baseline | - | 50 | 15 | 2 | 0 | 52% | 1 | 5 / 5 |
| gradient_sharpness · report | 1 | 50 | 15 | 0 | 0 | 0% | 1 | 5 / 5 |
| gradient_sharpness · report_sheet | 1 | 50 | 15 | 0 | 0 | 0% | 0 | 5 / 5 |
| hilbert_projection_theorem · baseline | - | 45 | 25 | 1 | 0 | 5% | 3 | 5 / 5 |
| hilbert_projection_theorem · report | 1 | 45 | 22 | 0 | 0 | 0% | 4 | 5 / 5 |
| hilbert_projection_theorem · report_sheet | 1 | 45 | 28 | 0 | 0 | 0% | 3 | 5 / 5 |
| diagonalizable · baseline | - | 65 | 28 | 1 | 0 | 8% | 1 | 4.5 / 5 |
| diagonalizable · report | 1 | 65 | 28 | 0 | 0 | 0% | 1 | 5 / 5 |
| diagonalizable · report_sheet | 1 | 65 | 29 | 0 | 0 | 0% | 0 | 5 / 5 |
| mse_vs_mae · baseline | - | 77 | 32 | 4 | 0 | 25% | 4 | 5 / 5 |
| mse_vs_mae · report | 1 | 77 | 32 | 0 | 0 | 0% | 4 | 5 / 5 |
| mse_vs_mae · report_sheet | 1 | 77 | 28 | 0 | 0 | 0% | 0 | 5 / 5 |

### Each unflagged defect, against the prediction

| defect | in the sheet? | predicted B | A | B |
|---|---|---|---|---|
| cholesky: grid over the title and captions | yes | fix | present | **partial**: text is on top, but the axis shows through the 85%-opaque backing |
| sharpness: `λ_min` label on the arrow and contour | yes | fix | present | fixed |
| hilbert: ball and supporting line over the title | yes | fix | present | fixed |
| hilbert: x teleports when its updaters attach | no | remains | present | present |
| hilbert: x leaves the frame mid-move | no | remains | present | present |
| diagonalizable: black wedges and bands around the grid | yes | fix | present | fixed |
| mse: the shape's name lags the morph | yes | fix | present | fixed |
| mse: gap in the p = 40 square | yes | fix | present | fixed |
| mse: diamond and circle off the bottom | yes | fix | present | fixed |
| mse: final caption on the x-axis (*missed in the baseline grading*) | yes | fix | present | fixed |
| hilbert: caption flush on the condition below it | – | – | **regression** | **regression** (inherited) |

The predictions held: A fixed 8 of 8 flagged and 0 of 10 unflagged, and B fixed the visible ones
and left the two mid-animation ones. The one miss was the Cholesky foreground fix, which only
half-worked.

## Findings

1. **Make the report point at code, and its fixes are one-line and reliable.** Every flagged
   defect was fixed in one pass with no new render errors, mostly by a single-line change
   (`aligned_edge=RIGHT`, `to_edge(RIGHT)`, moving a centre). They are also the high-value
   defects: two of the eight were each video's punchline equation (the stability condition, and
   `D = BAB⁻¹`) running off the frame. Being specific mattered. The baseline report said only
   "extends past the frame". The version used here names the `play` call site
   (`construct:22 > two_dimensions:94`), the edge and the distance.

2. **A text report cannot fix what it does not name, and blind moves can break things.** Arm A
   fixed 0 of the 10 unflagged defects. It also caused the one regression. It right-aligned the
   Hilbert caption, which slid it along the top edge of the condition below it, so the two now
   share an edge for about 3.5 units. Their boxes touch with a gap of 0.000 but never intersect,
   so no overlap threshold can see it (re-checked with the threshold at 0). A minimum-gap rule
   would: the closest legitimate text pair in that scene is 0.2 apart.

3. **The contact sheet finds the rest, except motion.** Arm B fixed 7 of the 8 unflagged defects
   visible in the sheet, plus 1 partially, with 2–7 more lines per scene. What survived is what
   end-of-play keyframes cannot show: x teleporting, and x leaving the frame mid-move. The baseline
   report also wrongly called "name lags the morph" a mid-animation defect. It shows in an
   end-of-play keyframe, and arm B fixed it from the sheet.

4. **Content was unaffected.** Rubric scores stayed at ceiling. The only change was diagonalizable
   item 3: the `D` equation clipped off the frame went from partial to met. On these prompts the
   rubric does not measure layout. Tim's layout scores and rankings will.

## For the architecture

- **Keep the deterministic checker as the first gate**, with code locations in its findings. It
  is cheap, adds 2–10% to render time, and has had no false positives in 23 renders so far.
- **A vision critic over the contact sheet is worth building.** In this run it found 8 of the 10
  defects the checker missed. Give it the beat's intent too, so it can judge semantics.
- **Two checker additions close the measured gaps.** A minimum gap between text boxes, for the
  regression above. And frames sampled between keyframes (`evals/film_strip.py` already makes the
  strip), for the two motion defects.
- **Render in parallel safely** (next section).

## Harness changes in this run

- **ManimCE's tex dir is not process-safe.** Loading a cached SVG writes and then deletes a scratch
  file `<hash>_.svg` beside it, and compiling new TeX deletes every non-SVG file in the dir. Two
  renders starting on a cold cache crashed in 3 of 10 trials (`FileNotFoundError`, or a
  `ParseError` on a half-written file). One revision render died this way. Each render now gets a
  private tex dir, seeded from the shared cache by hard links, and publishes new SVGs back
  atomically. A regression test runs 4 concurrent renders: it fails 3/3 on the old harness and
  passes 3/3 now. The parallel scene agents planned for the pipeline would have hit this
  constantly.
- **Renders are not bit-reproducible.** The same scene rendered twice differs in 0.5–1% of pixels
  in busy mid-transform frames (same frame index, 99th percentile ≤ 15/255). Compare renders with
  a tolerance, never by hash.
- **New tools:** `evals/film_strip.py` (a video at 1 fps as one image) and `evals/blind_packet.py`
  (shuffled labels, grading sheet, hashed key).

## Limitations

- **The reviser and the grader are the same model**, and that model graded the baseline. Edits had
  to cite evidence their arm was given, both edit lists were committed first, and B is nested in A.
  But "fix only what the report says" is a discipline here, not a guarantee. The clean replication
  uses fresh-context revisers, via the API or subagents.
- n = 5, one revision per arm, 480p, one pass.
- The Hilbert regression is counted once, though arguably it started as a corner touch in the
  baseline.

*Erratum and replication, 2026-12-25* ([fresh-reviser run](../2026-12-25-fresh-revisers/REPORT.md)):

- **Two defects were missed.** Two more baseline defects are visible in the sheet and are present
  in the baseline, in A and in B (frames at 49 s and 71 s):
  - the sharpness closing caption over the contours;
  - the mse L∞ square's edge through the `ŷ₁` label.
- **Corrected counts.** A fixed 0 of 12 unflagged defects. B fixed 7 + 1 partial of 12, and of
  the 10 visible in the sheet.
- **The replication.** Fresh-context revisers replicated B: 11 of 12. They did not replicate A:
  8 of 12, including both mid-animation defects, found by reading the code. Finding 2 above ("a
  text report cannot fix what it does not name") describes this run's discipline, not text
  feedback as such.
- **Cholesky grading.** The Cholesky "partial" in B looks identical to both fresh revisions, which
  the blind grading there called fixed.

*Erratum, 2026-12-26* ([checker v2 validation](../2026-12-26-checker-v2/REPORT.md)): three more baseline defects, found
by render_check v2, are present in both arms. They are the hilbert `p` label on C's edge, a v-grid
line through `v₂`, and the mse L1 diamond through `ŷ₁`. A fixed 0 of 15 unflagged defects, and B
fixed 7 + 1 partial of 15.

## Blind grading (Tim)

`blind/` holds each prompt's three versions as X, Y, Z, in an order shuffled per prompt, with
`grades.yaml` (rubric items per video, a 1–5 layout score, a ranking) and `GRADING.md`. The videos
are git-ignored. Rebuild them with the render commands below, then
`python evals/blind_packet.py evals/runs/2026-12-21-revision --arms baseline report report_sheet --seed 0`.

Key, not to be opened until grading is done: `blind/key.json`, sha256
`a0040e5963b76c99123f3ad4109f99ecd55466788796ee3733fdd6e8dc7f9cfa`.

## Reproduce

```bash
python -m pytest evals/tests -q
R=evals/runs/2026-12-21-revision
for p in cholesky_psd gradient_sharpness hilbert_projection_theorem diagonalizable mse_vs_mae; do
  python evals/render_check.py evals/runs/2026-12-20-baseline/$p/scene.py --out $R/$p/baseline/render
  for a in report report_sheet; do python evals/render_check.py $R/$p/$a/scene.py --out $R/$p/$a/render; done
done
python evals/summarize_run.py $R
```
