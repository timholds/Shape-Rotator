# Text-only revisers with checker v2's report (pre-registered)

Written and committed before any reviser was started.

## Why

In [the fresh-reviser replication](../2026-12-25-fresh-revisers/REPORT.md), with its errata, a
text-only reviser given render_check v1's report fixed 9 of the baseline's 15 unflagged defects
(A′). One given the same report plus the contact sheet fixed 13 (B′). render_check v2
([validation](../2026-12-26-checker-v2/REPORT.md)) now names 13 of those 15 defects in its text
report, with the lines that made the objects and where they collide. The other two, D9 and D10,
are for the vision critic.

The question: given v2's text report and no image, does a fresh reviser fix as much as the sheet
arm did? If it does, the scene agent's revision loop can run on deterministic text feedback, and
a vision critic is needed only for what geometry cannot see.

## Design

The same as A′ in the replication, with two changes:

- **Feedback.** `feedback.txt` is render_check v2's report on the baseline render. It is the
  checker at 5047179, which is also the code at the time of this plan. The report is the same as
  `../2026-12-26-checker-v2/posthoc/<prompt>/baseline/render.log`. It is ungrouped: one defect can
  give several findings.
- **Prompt.** `prompt.txt` is A′'s prompt with two differences:
  - the paragraph that describes the checker now describes v2;
  - each reviser gets its own scratch directory, `work/` in its folder. This closes the one
    isolation risk the replication found, a shared scratchpad.

Everything else is unchanged:

- **Revisers.** 5 subagents, one per prompt, each starting from an empty context and from the
  baseline `scene.py`.
- **Isolation.** No rendering and no code that imports manim. Nothing outside the folder may be
  opened, apart from manim's installed source. Each reviser writes `edits.md` and `audit.md`, and
  each audit is checked against the subagent's transcript.
- **Rendering.** `render_check` at 480p15. A render error goes back to the same reviser as its
  traceback alone, for at most 3 attempts.

The arm is called **A″** below.

## Measures

The 15 baseline defects are D1–D6, D8–D13 and N1–N3 (the D-list from
`../2026-12-26-checker-v2/PLAN.md`; D14 is N3). The other 8 are those v1 flags.

- **Defects fixed.** Each of the 15, and the 8 that v1 flags, is graded fixed, partial or
  remains. I grade each from frames and crops at the defect's own time and place. The crops are
  committed.
- **Regressions.** A regression is any defect absent from the baseline. I look for them in two
  places:
  - every row where `evals/compare_strip.py` shows the revision differs from the baseline;
  - every finding of v2's re-run on the revision that is not one of the 15, checked against a crop.
- **Content.** Each rubric item from `evals/benchmark.yaml` is graded met, partial or missed, as
  before.
- **Layout score,** 1–5, as before.
- **Residual v2 findings** on the revisions, against A′ and B′ re-checked by the same checker. I
  have those re-checks: `../2026-12-26-checker-v2/posthoc/<prompt>/{A2,B2}`.
- **Process:** lines changed, render attempts, and isolation.

**Not blind.** There is one new arm, so grading cannot be blind to arm. A′ and B′ keep their
committed blind grades, with the 2026-12-26 errata. To limit my bias, each defect is called from
a crop at a fixed time and place, and every regression call has its crop committed.

## Predictions

| | A′ (v1 text) | B′ (v1 text + sheet) | prediction for A″ | falsified if |
|---|---|---|---|---|
| v1-flagged fixed, of 8 | 8 | 8 | 8 | ≤ 6 |
| v2-named defects fixed, of 13 | 9 | 12 | 11–13 | ≤ 9 |
| D9, D10 fixed, of 2 | 0 | 1 | 0 | – |
| all fixed, of 15 | 9 | 13 | 11–13 | ≤ 9 |
| regressions, across 5 | 0 | 0 | 0–2 | ≥ 4 |
| rubric items lost | 0 | 0 | 0 | any |
| residual v2 findings, total of 5 renders | A′'s re-check | B′'s re-check | ≤ B′'s | – |

**Expected misses.** N2 (a v-grid line through `v₂`) was fixed by neither earlier arm. Its
finding names only a `Line` from a loop, and the grid has many of them. D2 (`λ_min` on the
contour) was missed by A′. Its finding is 0.11 units long.

## How to read the result

- **A″ ≥ 12 of 15, with ≤ 1 regression.** Text that names the defect is as good as the sheet on
  these scenes. The scene agent's loop runs on render_check v2's report, and the vision critic
  becomes the second gate, for what geometry cannot see.

  Next is the end-to-end pipeline, on new prompts and not these five: a planner, scene agents
  with render_check, a vision critic, then the assembler. These five scenes have now been used to
  design the checker and to test it. Further gains measured on them would mostly be overfitting.
- **A″ 10–11.** The report helps but does not close the gap. The missed defects will say why.
  Repeated findings and vague object names would point to grouping findings and naming loop
  members. A clearly named defect that went unfixed would point to the reviser.
- **A″ ≤ 9.** Naming the defect did not help, compared with A′. Debug it before building on it.

With n = 1 per prompt, one defect either way is noise. This tests the feedback on scenes that the
checker was designed on, so it is an upper bound for new scenes.
