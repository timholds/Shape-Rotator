# text_gap for small labels side by side: plan

Committed with the checker change and before the changed checker runs on any of the scenes below.

## The change

In the e2e run, two collisions between labels in a row went unreported: momentum Part3 and Part4, render 1. The vision
critic caught both, rated them major, and both were fixed. render_check v2's `text_gap` requires two facing text boxes to
share `MIN_SHARED_EDGE` = 0.30 units of edge. When two boxes sit side by side, the facing edges are their heights, and
one line of text at font size 26 is 0.28 tall, so the pair was never considered. The overlaps (9.9% and 3.1% of the
smaller box) were also under `text_overlap`'s 10%.

The new rule: facing boxes must share 0.30, or half the shorter facing edge (`SHARED_EDGE_FRACTION` = 0.5) if that is
less. Nothing else in the checker changes. Since the reference reports, there has been one other change, db72b7a, which
only stops a crash on a ValueTracker inside a group. A gap finding that overlaps now says `overlap by 0.19` instead of
`overlap slightly`.

## Renders

60 renders, listed in `jobs.txt`, all at low quality with the same command as before:
- the 28 renders of the checker-v2 validation: 25 graded and 3 held out. The reference is
  `2026-12-26-checker-v2/posthoc/`, made by checker 5047179;
- all 32 renders of the e2e run. The reference is each render's committed `render/` directory, also made by checker
  5047179.

Run from `evals/runs`:

```bash
xargs -P 3 -L 1 sh -c 'mkdir -p "$1" && python ../render_check.py "$0" --out "$1" > "$1/../render.log" 2>&1' < 2026-12-28-text-gap/jobs.txt
```

## Measures

`compare.py` matches each render's findings against its reference by kind, first time and detail. Only the overlap
wording is normalised. It reports:
1. **Recall:** whether momentum Part3 render 1 and Part4 render 1 now have a `text_gap` finding naming the two labels
   the critic named.
2. **Parity:** findings in the reference that are missing now, and new findings of any kind other than `text_gap`.
3. **New `text_gap` findings:** each one is reviewed against the frame at its time, with a ×3 crop of its boxes
   (`2026-12-26-checker-v2/review_pages.py`'s method). Each gets one class, as in the checker-v2 plan:
   - **real:** the two texts visibly run into each other or read as one block;
   - **minor:** they visibly touch, but a viewer reads them apart;
   - **false:** nothing visibly wrong, or the texts are deliberately one unit, such as the parts of one formula.
4. **Checker errors and overhead:** `checker_errors` for all 60 renders, and `check_overhead_s / render_wall_s`
   against the reference.

## Predictions

| | prediction | falsified if |
|---|---|---|
| recall on the two momentum collisions | 2 of 2 | either missed |
| reference findings missing now | 0 | any |
| new findings of other kinds | 0 | any not explained by db72b7a |
| new `text_gap` findings, the 28 checker-v2 renders | 0–5 | – |
| new `text_gap` findings, the 32 e2e renders, besides the two | 0–6 | – |
| precision of new `text_gap` findings, minor counted as real | ≥ 0.7 | < 0.5 |
| checker errors | 0 | any |
| median overhead | within 2 points of the reference | more than 5 points higher |

## What follows

- **Recall 2 of 2 and precision ≥ 0.7:** the change stays, and the report lists every new finding with its class.
- **Precision < 0.5:** the new rule is narrowed to boxes that actually intersect (gap < 0), which covers both momentum
  cases. That is reported as a post-hoc result, with the false findings that motivated it.
