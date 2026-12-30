# The critic's text timeline and tiny_text by drawn size: plan

Committed with both changes and before the changed checker runs on any of the scenes below. These are the two next steps
in `2026-12-28-harder-prompts/REPORT.md`.

## The changes

**1. A text timeline for the critic.**
- *The problem.* In the harder run, the critic made two serious claims that a caption never appears, in wagon Part2. Both
  were false: each caption came and went between two of the critic's sampled frames.
- *render_check.* At the end of every play, it now records every text mobject whose centre is inside the frame, as the
  viewer reads it: a Text's string, a formula's TeX, a number as drawn. Text in 3D space is recorded wherever it is,
  since its place on screen is unknown. This is done before keyframe dedup, so a play that changes nothing is still
  recorded. `report.json` gets a `text_timeline`: one entry per distinct text, with each run of play ends it was seen
  at, as `[first t, last t]`.
- *The critic.* Its message gets a `<text_on_screen>` section, one line per text, cut at 120 lines.
- *The critic's prompt.* Before it reports a caption, label or number as missing, the critic must look for it in that
  list. If the text is listed at times between its frames, it appears, and only its timing or duration can be faulted.
  If it is listed at the time of a frame where the critic cannot see it, it is hidden, and the critic says what hides it.

**2. tiny_text by drawn size.**
- *The problem.* At the same `font_size`, MathTex, Tex, DecimalNumber and Integer draw a digit 0.68 as tall as Text
  does: 11.1 px against 16.4 px at size 26, at 480p. So the check, which compared nominal sizes with
  `MIN_FONT_SIZE = 18`, passed TeX labels that draw smaller than the smallest Text it allows, such as PageRank Part4's
  numbers at 26.
- *The new check.* Sizes of TeX-drawn classes (SingleStringMathTex and its subclasses, DecimalNumber and its
  subclasses) are multiplied by `TEX_SCALE = 0.68` before the comparison. The threshold stays 18. A test re-measures the
  constant, so a ManimCE or TeX upgrade that changes it fails the suite.
- *Grouping.* One warning now covers all the text of one class at one size, keyed by (class, size), where before each
  text had its own. A row of twelve small tick labels is one fault, and as twelve warnings it would bury the defects in
  the report. The detail kept is from the keyframe with the most such texts.
- *The prompts.* scene.md and planner.md now say that sizes are in Text's terms and that TeX needs about half as much
  again. That affects later runs only and is not measured here.

Nothing else in the checker changes: no defect kind, threshold or frame bound.

## Renders

94 renders, listed in `jobs.txt`, all at low quality:
- the 28 renders of the checker-v2 validation, 25 graded and 3 held out;
- all 32 renders of the e2e run;
- all 34 renders of the harder run.

Each is checked twice:
- by the changed checker, into this directory;
- by the checker just before the change, at d911b51 (`render_check.py` and `layout_checks.py` from that commit), into
  scratch space. That run is the reference.

So every difference is due to this change alone. Run from `evals/runs`:

```bash
xargs -P 4 -L 1 sh -c 'mkdir -p "$1" && python ../render_check.py "$0" --out "$1" > "$1/../render.log" 2>&1' < 2026-12-30-text-timeline-tex-size/jobs.txt
```

The reference run uses the same command, with the old checker and the output paths moved to scratch space. Only the
new reports are committed. The reference can be remade from d911b51.

## Measures

`compare.py` computes 1 to 6.

1. **Recall on the two false claims.** Each caption must be in the timeline at a time when it is really on screen:
   - wagon Part2, render 01: "A video is a series of snapshots: 30 every second." within 3.7–7.3 s;
   - wagon Part2, render 02: "But real spokes all look alike, so which is which?" within 18.7–23.2 s.
2. **Defect parity.** Every defect, compared with the reference by kind, first time, first call site, last time and
   detail. Also `checker_errors`, and the median of `check_overhead_s / render_wall_s`.
3. **Old warnings kept.** Each reference tiny_text warning, mapped to its (class, nominal size), must have a warning
   for that group now.
4. **New warnings explained.** Each new (class, size) group must be a TeX-drawn class at a nominal size from 18 to
   26.4, the band that the scale moves below 18.
5. **Timeline size.** Lines of `text_on_screen` per render and characters added to the critic's message. Also renders
   whose list is cut at 120 lines.
6. **Critic recall.** These are critic and audit issues from the e2e and harder runs, all rounds, category
   `unreadable`, whose problem says text is too small. The critics judged them independently of any checker. For each,
   I record whether the reference and the new checker warn on the text it names, in the render it was about.
7. **Review of new warnings.** Each new group is judged on the keyframe at its `worst_t`, at 480p and with a ×3 crop
   of its boxes:
   - **small:** a viewer at 854×480 has to strain, or the text is visibly smaller than text in the same role in the
     scene;
   - **fine:** it reads easily at that size.
8. **Timeline spot check.** 12 keyframes are drawn at random (seed 20261230) from the new reports. In each frame,
   every text is classed as:
   - **listed and visible;**
   - **listed but not visible:** a false presence, which could talk the critic out of a true claim;
   - **visible but not listed:** a miss. Text drawn as an SVG or shape is not a text mobject and is not counted.

## Predictions

| | prediction | falsified if |
|---|---|---|
| recall on the two false claims | 2 of 2 | either missing |
| defects different from the reference | 0 | any |
| checker errors | 0 | any |
| median overhead | within 1 point of the reference | more than 3 points higher |
| reference warnings with no group now | 0 | any |
| new groups outside the TeX 18–26.4 band | 0 | any |
| PageRank Part4, final render: its DecimalNumber labels at 26 warned | yes | no |
| renders with a tiny_text warning, reference → new | rises, by 15 to 45 of 94 | – |
| new groups judged small | ≥ 0.5 of them | < 0.3 |
| critic small-text complaints warned on | more now than in the reference | not more, if any is about TeX |
| spot check: false presences in 2D scenes | 0 | any |
| spot check: misses | 0 | any |
| `text_on_screen` lines per render | median ≤ 30 | – |
| renders cut at 120 lines | ≤ 3 | – |

## What follows

- **Recall 2 of 2 and parity:** both changes stay.
- **New groups judged small < 0.3:** the scale is a measurement and stays. But it would mean 18, in Text's terms, is
  stricter than readability needs. Lowering `MIN_FONT_SIZE` for all classes is then proposed as its own change, with
  its own re-check.
- **Any false presence:** the timeline's on-screen rule is narrowed before the critic relies on it. For example, a text
  under an opaque filled shape would need an occlusion test.
- **Not measured here: whether the critic, given the timeline, stops making absence claims, and whether it still
  raises true ones.** That needs critic runs. The natural test re-runs the critic on wagon Part2 renders 01 and 02, the
  false claims, and on the renders behind the 7 real serious issues of the harder run. It is a separate step.
