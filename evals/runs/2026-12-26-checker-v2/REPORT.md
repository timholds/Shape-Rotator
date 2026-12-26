# Checker v2: every graded layout defect flagged, plus three the gradings missed

Plan: [PLAN.md](PLAN.md), committed (9d5ac1e) before v2 ran on any graded scene. The checker was
frozen at d29137d.

render_check v2 adds five geometry checks to v1's text-box checks:

- stroke crossing text (`stroke_text`);
- shapes off the frame, including between keyframes (`shape_offframe`);
- jumps;
- text gaps;
- plane coverage (`plane_gap`).

On the 25 graded renders, the frozen checker flags **29 of the 29** in-scope graded defect
instances, and nothing for the 7 left to the vision critic.

- **Precision.** Of its 68 findings, 64 are real: 49 graded and 15 that the gradings missed. Three
  more are minor, and 1 is false, so precision is 0.94, or 0.99 counting the minor ones as real.
- **Held out.** All 5 findings on the held-out 2025 scenes are real.
- **New defects.** The 15 new findings are three defects present since the baseline. One of them
  is the crossing that the replication had called A′'s regression: it was in the baseline all
  along.
- **Cost.** v2 costs about 5 s of checking per render: 14% of render time, against v1's 6.6%.
- **Checker bugs.** The review found four, fixed post-hoc. The fixes remove the false finding,
  recover a missed one, and make the reported locations usable.

This is the deterministic critic the replication asked for. On these scenes it now covers
everything the sheet arm fixed beyond the text arm.

## Results

`python evals/runs/2026-12-26-checker-v2/collect.py --score` gives the recall and precision
tables. Every finding, its class and a note are in [review.yaml](review.yaml). The evidence is in
`review/<render>.jpg`, one row per finding, in the same order. Each row shows the frames at the
finding's first and last time, and a ×3 crop where the finding names a place.

### Recall, frozen checker

| check | in-scope instances | flagged |
|---|---|---|
| stroke_text | 17 (D1–D4, D12–D14) | 17 |
| shape_offframe | 5 (D6, D11) | 5 |
| jump | 3 (D5) | 3 |
| text_gap | 2 (D7) | 2 |
| plane_gap | 2 (D8) | 2 |
| **all** | **29** | **29** |
| vision only (D9 name lag, D10 p = 40 gap) | 7 | 0, as planned |

The defects behind these instances:

- **Two mid-animation defects** that no keyframe shows, both matched in all 3 renders that have
  them:
  - D6, hilbert's x leaving the frame. The checker sees x inside the frame at the play's start and
    end, and past it in 5 samples between.
  - D5, x teleporting when its updaters attach: 2.83 units, on the play's first frame.
- **The two sheet-only defects** that only the image arm had fixed:
  - D2, the `λ_min` label on the contour;
  - D13, the L∞ square through `ŷ₁`.
- **Cholesky's partial grid.** In B, A2 and B2 the axis shows through an 85%-opaque backing. As
  planned, v2 does not flag it: the grid is a NumberPlane drawn below the text.

### Precision, frozen checker

| set | check | findings | graded | new | minor | false | precision |
|---|---|---|---|---|---|---|---|
| the 25 | stroke_text | 49 | 32 | 15 | 2 | 0 | 0.96 (1.00) |
| | shape_offframe | 7 | 7 | 0 | 0 | 0 | 1.00 |
| | text_offframe, mid-play | 3 | 3 | 0 | 0 | 0 | 1.00 |
| | jump | 3 | 3 | 0 | 0 | 0 | 1.00 |
| | plane_gap | 2 | 2 | 0 | 0 | 0 | 1.00 |
| | text_gap | 4 | 2 | 0 | 1 | 1 | 0.50 (0.75) |
| | **all** | **68** | **49** | **15** | **3** | **1** | **0.94 (0.99)** |
| held out | stroke_text, shape_offframe | 5 | – | 5 | 0 | 0 | 1.00 |

The precision column counts minor as false, with minor counted as real in parentheses.

The held-out set is small: two scenes, 31 s of video. The third, `learning_rate_warmup`, is a
`ThreeDScene`, which v2 skips. Its findings are real:

- the sharp-minimum parabola runs 10.5 units off the top of the frame, past its own axis;
- the same parabola crosses its own label on both sides;
- a line, a moving point and its segment run through the `p (Projection)` label.

### Predictions

| | prediction | outcome | |
|---|---|---|---|
| recall, in scope | 26–29 of 29 | 29 | held |
| D9, D10 | not flagged | 0 of 7 | held |
| partial cholesky (B, A2, B2) | not flagged | not flagged | held |
| precision, the 25 | 0.6–0.85 | 0.94 (0.99) | **above the range** |
| precision, held out | within 0.2 of the 25 | 1.00 | held |
| new defects found | ≥ 1 | 3 distinct, in 9 renders | held |
| v1 parity | identical | identical in all 28 (see below) | held |
| overhead | median ≤ 20%, max ≤ 35% | median 14.0%, max 29.8% | held |
| checker errors | 0 | 0 in 28 | held |

**v1 parity.** For each render, the keyframe findings of the v1 kinds match the committed v1
report in kind, time span and keyframe count. The details differ only in two later v1 additions
that the baseline run's reports predate: the edge and distance ("past the right edge by 0.41"),
and "around x=..". `collect.py` compares the details with those cut.

## Findings

1. **The geometry the revisers re-derived by hand, the checker now measures directly.** All 29
   in-scope instances are flagged, including both mid-animation defects. Each finding names the
   scene-file lines that made the objects involved, for example:

   > Square (made at <lambda>:172) is drawn over MathTex('\hat y_1') (made at perpendicular:156),
   > crossing its glyphs for 0.20 units

   That is the text a reviser needs to act on, and it is what the text arm lacked. This recall
   checks the implementation; it does not estimate recall on new scenes. These defects were the
   design spec, and the fixtures were written from them (*Limitations*).

2. **Most of v2's other findings are real defects that the gradings missed.** Three distinct
   defects, each present since the baseline:

   | | defect | baseline | A | B | A2 | B2 |
   |---|---|---|---|---|---|---|
   | N1 | hilbert: the `p` label sits on C's edge, the supporting line and the inflating ball | ✓ | ✓ | ✓ | fixed | fixed |
   | N2 | diagonalizable: a v-grid line runs through the `v₂` label | ✓ | ✓ | ✓ | ✓ | ✓ |
   | N3 | mse: the L1 diamond's edge runs through `ŷ₁` (55–59 s) | ✓ | ✓ | ✓ | ✓ (= D14) | fixed |

   The frozen checker flagged N2 in baseline, A and B, but missed it in A2 and B2 (finding 4). N3
   corrects the replication. Its grading called the crossing in A2 a regression, "in the baseline
   it meets the x-axis away from the label". The baseline's crops at 55.5 and 58.5 s show the same
   crossing as A2's. So A′ made no regression (*Errata*).

3. **What is minor or false is the checker measuring the wrong box.**
   - **False:** hilbert B#1. B gave its title and statement background boxes. text_gap measured
     boxes that include the backing, so the boxes touched while the glyphs were 0.07 apart.
   - **Minor:** the baseline's condition lines touch, overlapping by about 1 unit. The 12-21 run
     judged this acceptable, and called A's 3.5-unit flush version a regression (D7).
   - **Minor, contested:** B's ball passes behind the title band (B#2, B#3). B's grading took
     this as the fix for D4. Under D3 and D12's standard it is still a collision.

4. **The review found four checker bugs, all fixed post-hoc.** Commits 05af5a4, 636422e and
   5047179 came after the frozen run, and the rerun of all 28 renders is in `posthoc/`:

   | bug | effect in the frozen run | fix |
   |---|---|---|
   | text_gap measured background boxes | the one false finding | measure the glyphs |
   | a straight line that runs off the frame counted as background, below text too | N2 missed in A2 and B2, whose v-grid was widened to run off-screen | such a line is exempt from shape_offframe, and from being hidden under a backing, but not from crossing bare glyphs |
   | a crossing's location was a centroid | the parabola crossing its label on both sides was located between the arms, where there is no curve | the midpoint of the longest crossing, clipped to the glyph box |
   | the location had no time | a label that a transform moves was elsewhere at `first_t`, so the location pointed at empty grid | each finding records `worst_t`, and the summary says "(as at t=...)" |

   **Post-hoc result.** It has 74 findings on the 25:

   - **removed:** the false text_gap finding;
   - **added:** N2 in A2 and B2;
   - **added:** five minor findings, where a v-grid line through `v₁`'s arrow tip touches the foot
     of the subscript, in all five diagonalizable versions;
   - **unchanged:** recall stays 29 of 29.

   Precision is 0.89 counting minor findings as false, and 1.00 counting them as real. The
   classes are in `posthoc/review.yaml`.

5. **One defect produces several findings.** The cholesky grid gives 6 findings, one per text it
   crosses, and N1 gives 3, one per stroke. Overall there are 49 findings for 29 graded
   instances. A reviser reads them all, so the report should group findings by the stroke and by
   the text involved before v2 feeds a loop.

6. **Cost.** Checking takes a median of 4.9 s per render, out of 31 s of rendering. v1 took 2.0 s
   of 28 s. The post-hoc checker costs the same: median 14.8%, max 28.5%. Gradient sharpness is
   the costliest, at 28–30%. That scene is short (16–20 s to render) and has long contour paths,
   but I have not profiled it. The 3 samples per second add 3,450 samples over 1,527 s of video.
   No checker errors occurred in the 28 renders.

## For the architecture

- **v2 is the first gate.** Its findings cover every defect the sheet arm fixed beyond the text
  arm, and three that both arms and every grading missed. The pre-registered next step follows: a
  fresh text-only arm given v2's report, against the sheet arm. On these defects, the text arm
  should then match the sheet arm.
- **The vision critic keeps what geometry cannot see.** In this set that is the name lagging the
  morph and the p = 40 gap: 7 instances, none of them flagged by v2. It should also judge the
  contested calls, such as a ball passing behind a title band.
- **Group findings, and bound them per render,** before a reviser reads them (finding 5).
- **Use glyph boxes for v1's text checks too.** text_offframe and text_overlap still measure
  boxes that include the backing. A backing past the frame edge is invisible against a black
  background, and v1's checks would still flag it.

## Limitations

- **The recall set is the design spec.** The checks and fixtures were written from these defects'
  descriptions, by someone who had seen the scenes. 29 of 29 shows the implementation does what it
  was designed to. It does not show that it will find defects of these kinds in new scenes at that
  rate.
- **The review is not blind.** I matched and classified every finding myself, knowing the
  version. Each call is in `review.yaml` with its evidence page.
- **The held-out set is small:** two 2D scenes, 31 s of video, 5 findings. 3D scenes are not
  checked.
- **Everything is at 480p.** The thresholds are in scene units. Whether a 0.03-unit crossing is
  visible depends on the resolution.
- **Recall on N1–N3 is not measured.** They were found by v2, so they say nothing about its recall.
  A defect that v2 and every grading missed would not show up here.

## Errata to earlier runs

The three new defects, N1 to N3, and the corrected D14 change the counts in the earlier reports:

- **2026-12-20 baseline:** 15 unflagged defects, not 12.
- **2026-12-21 revision:**
  - A fixed 0 of 15.
  - B fixed 7 + 1 partial of 15. N1, N2 and N3 are present in both arms.
- **2026-12-25 replication:**
  - A′ fixed 9 of 15 (+N1). B′ fixed 13 of 15 (+N1, +N3).
  - **A′ made no regression.** Its L1 diamond through `ŷ₁` was in the baseline, and B′ fixed it.
    The prediction "regressions across the 5 A′ revisions ≥ 1" therefore **failed**.
  - Finding 3, "blind geometry moves still break things", loses its A′ instance. Its remaining
    support is the 12-21 A regression, the hilbert caption flush on the condition.
  - The summary's "the sheet avoided the text arm's one regression" should read "the sheet fixed
    one more baseline defect".

Each report carries a matching erratum. Their `run.yaml` files are unchanged.

## Reproduce

```bash
cd evals/runs
xargs -P 2 -L 1 sh -c 'mkdir -p "$1" && python ../render_check.py "$0" --out "$1" > "$1/../render.log" 2>&1' \
  < 2026-12-26-checker-v2/jobs.txt   # at d29137d; jobs_posthoc.txt at 5047179
cd ../..
python evals/runs/2026-12-26-checker-v2/collect.py --score
python evals/runs/2026-12-26-checker-v2/review_pages.py
python evals/runs/2026-12-26-checker-v2/collect.py --dir posthoc --score
python evals/runs/2026-12-26-checker-v2/review_pages.py --dir posthoc
```
