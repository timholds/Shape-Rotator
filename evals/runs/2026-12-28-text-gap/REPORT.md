# text_gap for small labels side by side: report

**Result.** The rule as pre-registered caught both momentum collisions, but 5 of its 7 new findings were false, which
falsified it (precision 0.29 against a floor of 0.5). The plan's fallback was to narrow the rule to text boxes that
actually intersect. With that, it catches both collisions and adds nothing else on 60 renders: precision 2/2, no
finding lost, and no checker errors. The remaining blind spot is two small labels side by side that come within 0.05
units without touching. It is narrower than before, but it still exists.

## What ran

`PLAN.md` was committed with the first rule (8babaab) before the checker ran on any of the scenes. Each rule ran once
on the same 60 renders (`jobs.txt`: the 28 of the checker-v2 validation and the run's 32), and `compare.py` compared
each against the reference reports made by checker 5047179.

| | first rule (8babaab) | narrowed rule (this commit) |
|---|---|---|
| needs this much shared edge | 0.30, or half the shorter facing edge if less | the same for boxes that intersect; 0.30 otherwise, as in v2 |
| recall on the two momentum collisions | 2 of 2 | 2 of 2 |
| reference findings missing | 0 | 0 |
| new findings of other kinds | 0 | 0 |
| new `text_gap`, 28 checker-v2 renders | 0 | 0 |
| new `text_gap`, 32 e2e renders | 7 (2 momentum, 5 softmax Part4 render 1) | 2 (the momentum ones) |
| precision of new findings | 2/7 = 0.29 | 2/2 |
| checker errors | 0 | 0 |
| median overhead, all 60 (reference 15.8%) | 17.4% | 17.6% |

The overhead rose 1.8 points, inside the predicted 2. Split by set, it went down on the checker-v2 set (13.4% against
14.6%) and up on the e2e set (18.8% against 16.5%). The e2e reference was measured inside the pipeline run, under
different load. The rule adds one comparison per pair of boxes, so this is noise, not cost.

`compare.txt` is the narrowed rule's comparison. `first_rule/` holds the first rule's reports and comparison output.

## The new findings, reviewed

Each finding was judged on the frame at its time and a ×3 crop of its boxes (`review/`).

- **momentum Part3 render 1, real.** "distance to minimum" and "momentum: 0.09 at step 20" overlap by 0.12 units: the
  last "m" of one runs into the first "m" of the other.
- **momentum Part4 render 1, real.** "plain GD" and "tuned momentum" overlap by 0.19 units: the "D" sits on the "t".
- **softmax Part4 render 1, 5 findings, false** (first rule only; the page is
  `review/e2e__softmax_temperature__Part4__01.jpg`). Each pairs neighbouring parts of one `MathTex`,
  `e^{(2.0-1.0)/T} = e^{1/T}`: for example `2.0` and `e^{(`, or `)/` and `T}`. The scene wrote the formula in steps
  (`Write(f[3:10])`), which puts each part in the scene as a text of its own. LaTeX sets them 0.03 to 0.04 apart,
  which is ordinary spacing inside a formula. The plan classes a formula's parts as one unit, so these are false.

The first rule added nothing on the 28 checker-v2 renders. All of its false findings came from this one scene's way
of writing a formula. D7, the one ground-truth `text_gap` defect in that set (hilbert,
versions A and B), is still found by both rules.

## Predictions

| prediction | result |
|---|---|
| recall 2 of 2 | held under both rules |
| 0 reference findings missing | held under both rules |
| 0 new findings of other kinds | held under both rules |
| 0–5 new `text_gap` on the 28 checker-v2 renders | held: 0 |
| 0–6 new on the 32 e2e renders besides the two | first rule: 5, held; narrowed: 0, held |
| precision ≥ 0.7 (falsified below 0.5) | **falsified** for the first rule (0.29); the narrowed rule is 2/2, but it was chosen after seeing the data |
| 0 checker errors | held |
| overhead within 2 points | held: +1.6 and +1.8 |

The narrowed rule was the plan's pre-stated fallback, not a fit made after the fact. Its result is still post hoc,
though: it was measured on the same renders whose false positives triggered it. Its precision outside these 60
renders is unmeasured. The next run of the pipeline is a fresh test.

## The change

`evals/render_check.py`, `_text_gaps`. Before (v2):

```python
gap, shared = lc.box_gap((a.x0, a.y0, a.x1, a.y1), (b.x0, b.y0, b.x1, b.y1))
if shared < MIN_SHARED_EDGE or gap >= MIN_TEXT_GAP:
    continue
```

After:

```python
ab, bb = (a.x0, a.y0, a.x1, a.y1), (b.x0, b.y0, b.x1, b.y1)
gap, shared = lc.box_gap(ab, bb)
if gap >= MIN_TEXT_GAP or shared <= 0:
    continue
need = MIN_SHARED_EDGE
if gap < 0:  # only boxes that intersect: the parts of one MathTex sit this close by design
    need = min(MIN_SHARED_EDGE, SHARED_EDGE_FRACTION * lc.facing_span(ab, bb))
if shared < need:
    continue
```

`layout_checks.facing_span` gives the shorter of the two facing edges: the heights when the boxes sit side by side, the
widths when one is above the other. `SHARED_EDGE_FRACTION` = 0.5. Boxes that intersect by 10% of the smaller box or
more are still left to `text_overlap`. A gap finding that overlaps says by how much (`overlap by 0.19`).

Tests:
- `test_facing_span` covers the geometry.
- Fixture `SideBySideLabels`, the momentum Part4 labels, must give one `text_gap`. Its spaced twin must give nothing.
- Fixture `FormulaInParts` writes a formula in two slices, like softmax. Under the first rule it gives the same five
  false findings, and under the narrowed rule none, so it guards the narrowing.

## What is still not caught

- Two small labels side by side whose glyph boxes are 0 to 0.05 apart, without touching. A viewer probably reads them
  as one phrase, but the checker does not flag them unless they share 0.30 of edge, which a single line at font size
  26 or below never does. A fix that would cover them: keep the relative threshold for every gap, and skip pairs that are
  parts of the same `MathTex` or `Tex`. That fits this data equally well (it removes exactly the five false findings),
  but it was not the pre-registered fallback and is not tested here.
- Shapes touching shapes, such as the bayes Part1 boxes. Out of v2's scope by design.
