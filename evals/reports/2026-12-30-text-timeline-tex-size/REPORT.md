# The critic's text timeline and tiny_text by drawn size: report

**Result.**
- **The text timeline works, after a fix.**
  - Both captions behind the false claims in wagon Part2 are in it, at times when they are on screen.
  - A spot check of 12 random keyframes found no listed text missing from the frame and no visible text missing from
    the list.
  - The post-hoc comparison found one scene where the list was wrong. In gradient Part2, a 3D scene that moves its
    camera, the list had five captions as on screen when they were below the frame. A checker bug caused this; it was
    fixed after the run (below).
  - It adds a median of 19 lines (951 characters) to the critic's message, and no render reached the 120-line cut.
  - Not measured here: whether the critic, given the list, stops making false absence claims. That needs critic runs.
- **tiny_text by drawn size is a correct measurement, and only a partial answer.** Defects are unchanged, every new
  warning is in the predicted band, and PageRank Part4's labels are now warned. But of the 46 distinct new groups only
  15 look small to a viewer (0.33). That misses the predicted 0.5 but is above the 0.3 that would have falsified it.
  Of the 22 critic complaints about small text, it warns on 6, against 0 before (one of the 6 only partly, and in
  another the complaint is mostly about contrast). Most of the rest are about the smallest part of a formula (`\tfrac`,
  exponents), or TeX that is above the threshold but visibly smaller than the `Text` beside it. A single height
  threshold per mobject cannot see either.
- **The validation found two checker bugs. Both were fixed after the registered run and are reported separately below.**
  - *A background rectangle made text measure larger.* This bug was in this change. ManimCE derives `font_size` from
    height, so a padded rectangle added with `add_background_rectangle` made a label at 26 measure 34. The fix adds
    or extends 10 warnings in 10 renders, among them the label in one more critic complaint.
  - *The 3D frame was in the wrong place after a camera move.* This bug dates from 7c3116f. In a 3D scene that moves
    its camera's frame centre after the first frame, the checker measured text fixed in the frame against the moved
    frame. Cairo draws that text where the first frame put it. The result was false off-frame defects and missed real
    ones. The timeline would also have listed captions that sit below the frame as on screen, in gradient Part2, the
    scene where the critic's true blocker was that no caption ever shows.

## What ran

`PLAN.md` and `jobs.txt` were committed with both changes (bdbca7d) before the changed checker ran on any scene. Both
checkers then ran, interleaved, on the same 94 renders: the changed one, and the reference, which is d911b51's
`render_check.py` and `layout_checks.py`. Every render ran under both, except gradient Part4 render 02, which fails
under both (its author's deliberate `ValueError`). `compare.py` computes measures 1 to 6 into `compare.txt` and draws
the review sheets in `review/`:
- `G01`–`G62`: the new groups;
- `S01`–`S12`: the spot check;
- `P01`–`P10`: the post-hoc groups.

The `report.json` files committed here are the registered checker's (bdbca7d), not the post-hoc one's. `posthoc.txt`
is the post-hoc checker's comparison with them.

## Predictions

| prediction | result |
|---|---|
| recall on the two false claims: 2 of 2 | **held.** Render 01's caption is listed at 4.0–7.0 s (on screen 3.7–7.3 s); render 02's at 18.93–23.13 s (on screen 18.7–23.2 s) |
| defects different from the reference: 0 | **held**, 0 in 94 scene reports |
| checker errors: 0 | **held** |
| median overhead within 1 point of the reference | **held**, 18.8% against 18.3% |
| reference warnings with no group now: 0 | **held, but vacuous.** The reference had no `tiny_text` warning at all, because every author kept nominal sizes at 18 or more |
| new groups outside the TeX 18–26.4 band: 0 | **held**, 0 of 62 |
| PageRank Part4, final render: its labels at 26 warned | **held** (G54) |
| renders with a warning rise by 15 to 45 of 94 | **held**: 0 → 39 |
| new groups judged small ≥ 0.5 (falsified < 0.3) | **missed, not falsified**: 15 of 46 distinct groups (0.33), or 18 (0.39) if the 3 mixed groups count as small. Over all 62 groups, with repeats across renders of one scene: 22 (0.35), or 26 (0.42) |
| critic complaints warned on: more than the reference | **held**: 6 of 22, against 0 |
| spot check: false presences in 2D scenes: 0 | **held**, 0, and 0 in the two 3D frames drawn. But outside the sample, the post-hoc comparison found 10 false presences in 3D: gradient Part2 renders 01 and 02, five captions each, from a checker bug since fixed |
| spot check: misses: 0 | **held** |
| `text_on_screen` lines per render: median ≤ 30 | **held**: median 19, max 48 |
| renders cut at 120 lines: ≤ 3 | **held**: 0 |

## The text timeline

- **Recall.** Each caption is listed at the play ends that fall inside its time on screen. The critic's frames at
  wagon Part2 render 01 missed "A video is a series of snapshots: 30 every second." between 3.7 and 7.3 s, and its list
  now has it at 4.0–7.0 s.
- **Spot check.** The 12 keyframes (seed 20261230, `review/S01`–`S12`) come from 11 scene reports in all three sets,
  including two 3D scenes: learning_rate_warmup and gradient Part4. Every text listed at the frame's time is visible
  in it, and every visible text is listed. A formula written in parts (`Write(f[3:10])`) is listed part by part, as
  ManimCE holds it. That is longer to read, but true.
- **Cost.** Median 19 texts per scene report, max 48; median 951 characters added to the message, max 2,163. A critic
  message already carries several images, so this is small.
- **Not measured.** Whether the critic uses the list as its prompt asks: it should drop absence claims for listed text,
  and still report text that is listed but not visible as hidden. The spot check did not draw a 3D frame whose camera
  centre had moved. That case was wrong until the second post-hoc fix below.

## tiny_text by drawn size

### The new warnings, reviewed

Each group was judged on its keyframe at 480p, with its boxes outlined, above a crop of them (`review/G*.jpg`). A
group repeated across renders of one scene is judged once: 46 distinct groups out of 62. Nine of the 46 were judged
from an identical group in a sibling render, not viewed on their own: G14, G21, G22, G27, G28, G37, G40, G44 and G47.

| judged | distinct groups | |
|---|---|---|
| small | 15 | G01 (G02), G05 (G07, G09), G10, G11, G12 (G13), G14, G15, G23, G33, G34, G35, G39 (G42), G50 (G52), G59, G61 (G62) |
| mixed | 3 | G26 and G28 (G30): the `z_i` row label is small, the values are fine; G47: the network labels are fine, the 4 `\tfrac` gradient tags are small |
| fine | 28 | G03, G04 (G06, G08), G16 (G18), G17 (G19), G20, G21, G22, G24, G25, G27 (G29), G31, G32, G36, G37 (G38), G40 (G43), G41, G44, G45, G46, G48, G49, G51 (G53), G54, G55, G56, G57, G58, G60 |

What separates the two at the same drawn size, about 16 to 18 in `Text` terms:
- **Reads fine:** isolated numbers and short tick labels. Examples: bayes's percent axis, fourier's ±1, softmax's
  probabilities, pendulum's degree ticks, backprop's node labels, and PageRank's bars (G54) within their own scene. The
  shrink noted in grading was across scenes, Part3's `Text` against Part4's `DecimalNumber`.
- **Small:**
  - running text: the mse_vs_mae caption, bayes's legend, "θ₀ in radians";
  - subscripts, accents and exponents: î and ĵ, `z_i/T`, softmax's exponent parts;
  - thin coloured symbols: "∝ κ";
  - text drawn smaller than other text in the same role: dice's 1/6 tick, the degree ticks at 22 in gradient Part3 and
    wagon Part4.

So the threshold flags isolated numbers that read well, and misses the pieces of a formula that do not. 18 in `Text`
terms is about right for running text and too strict for a lone number.

### Critic complaints about small text

These are the 23 critic and audit issues of category `unreadable` whose problem says the text is small, from the e2e and
harder runs (measure 6). One, gradient Part2 render 02's "f_x = 0.9", is about contrast: dark text on a dark box. That
leaves 22.

| | complaints | where |
|---|---|---|
| warned by the new check | 6 | dice Part1 1/6; momentum Part4 "∝ κ"; pendulum Part4 "θ₀ in radians"; wagon Part4 render 02 ticks and 60°/132°; gradient Part1 "y" (the complaint is mostly about contrast on the dome); backprop Part3's "dL/dw₁ = −8" tag (partly: its "−8" is in G41, but the complaint is about its `\tfrac`) |
| script-size part of a formula of normal size | 7 | `\tfrac` in determinant Part3, momentum Part2, gradient Part1, svd Part2 and Part3, and wagon Part2 (1/30); softmax Part1's exponents |
| above the threshold, but smaller than the `Text` beside it | 8 | `Tex` captions in momentum Parts 1, 3 and 4, pendulum Part2 and svd Part4; wagon Part2's per-second lines and Part3's table (`MathTex` at 30); wagon Part4's `DecimalNumber` at 28 inside a `Text` sentence |
| missed because of the background-rectangle bug | 1 | momentum Part1 render 02's "−η∇f" at 26; warned after the fix |

The reference warned on none of the 22.

The two classes the check misses need different tools:
- *Script-size parts* would need the height of a formula's smallest glyph, not of the formula.
- *Relative size* is a matter of consistency, not legibility. The prompts now address it at the source: scene.md and
  planner.md say sizes are in `Text` terms and TeX needs about half as much again. That affects later runs only and is
  not measured here.

## Fixed after the registered run

Both fixes came from looking at frames during the review: the critic complaint about momentum's "−η∇f", and sheet P06,
whose boxes sat on empty sky. Each is tested by a fixture scene. Their effect on the 94 renders is in `posthoc.txt`;
the registered results above are unchanged.

### 1. A background rectangle made text measure larger

- *The bug.* ManimCE derives `font_size` from a mobject's height. `add_background_rectangle` adds a padded
  `BackgroundRectangle` as a submobject, which raises the height. A `MathTex` at 26 then reads 34.4, and a `Text` at
  26 reads 33.4, so neither was ever warned. 44 of the 94 renders' scene files use background or surrounding
  rectangles.
- *The fix.* `_font_size` now scales the reported size by the share of the height that is glyphs (`_glyph_share`).
  Fixture `TinyBehindBackground`: a `MathTex` at 24 on a rectangle is warned at 24.0; a `Text` at 26 on one is not.
- *Its effect.* With this fix alone, no defect changes. 10 warnings change in 10 renders (`P01`–`P10`): 8 new
  groups, and 2 that gain a text (backprop Part3's node labels, 10 → 11; gradient Part1's, 1 → 2). As 6 distinct
  groups:
  - small: momentum Part1's "−η∇f";
  - mixed: gradient Part2's "f_x = 0.9", "f_y = 1.2" and "P", whose main glyphs read and whose subscripts do not;
  - fine: svd's v₁ and v₂ in Parts 2 and 3, gradient Part1's u, and backprop's added label.

  Two more critic complaints are now warned on: momentum Part1 render 02's "−η∇f", which makes 7 of 22, and gradient
  Part2 render 02's "f_x = 0.9". The second is mostly about contrast, so it stays out of the count.

### 2. Text fixed in a 3D frame, after the camera moves

- *The bug.* 7c3116f made the checker's frame follow the 3D camera's `frame_center`. But ManimCE's Cairo camera builds
  its drawing context once, at the first frame, and keeps its transform; only `MovingCamera` rebuilds it. So a
  `frame_center` set before the first frame shifts text fixed in the frame, which is the case 7c3116f handled. A
  `move_camera(frame_center=...)` later shifts the 3D objects but not that text, and the checker followed the camera
  anyway.
- *How it was confirmed.* A scratch scene moves the centre after the first frame. Its label's ink is centred at pixel
  (523, 240). The old frame put the label at (613, 186), and the new one puts it at (523, 240).
- *The fix.* For `Camera` and `ThreeDCamera`, the frame centre is now read from the Cairo context's transform, once it
  exists. Fixture `ThreeDCentreMovedLater`: the caption stays on screen, is not reported off the frame, and is in the
  timeline at both play ends.
- *Its effect.* 3 of the 94 scene reports change: gradient Part2's three renders. No other scene moves its frame
  centre after the first frame. Gradient Part4 moves its camera too, but not its centre.
  - *Defects, renders 01 and 02:* 2 go and 8 come in each. The formula lines are past the left edge, not the top, and
    all five captions are past the bottom. The frames agree: the captions cannot be seen, which is the critic's blocker
    on render 02.
  - *Defects, render 03:* all 21 go. Its formulas are inside the frame and fully visible.
  - *Timeline, false presences.* In the registered run, renders 01 and 02 listed all five captions as on screen, though
    they are below the frame: for example "Up close, the hill is nearly flat" at 6.53–12.33 s. This is the case the plan
    warned against, a list that could talk the critic out of a true claim. The prompt's rule would still have let the
    critic report them as hidden, by the edge of the frame, but the list itself was wrong.
  - *Timeline, misses.* The registered run missed f(x, y) after its first second and z ≈ … throughout, and in render 03
    the 19 parts of the second formula line.

  The spot check drew no frame from these renders, so it could not have seen this.
- *What it corrects elsewhere.* `2026-12-28-harder-prompts/REPORT.md` said that 7c3116f, re-run on gradient Part2's
  first render, reports "the formula past the left edge, a caption past the bottom and a formula past the top". The
  formula past the top was false. The checker still missed the four later captions below the frame. That report now
  says so. Neither error reached a scene agent: the harder run's agents used the checker from before 7c3116f.

## What follows

1. **Critic runs, to measure the timeline's effect.** Two kinds of render:
   - the renders of false claims: wagon Part2 renders 01 and 02;
   - the renders of true ones: the 7 real serious issues of the harder run. Among them are gradient Part2's captions,
     which really never show; the timeline must not talk the critic out of that claim.

   This needs the API, or stand-in agents as before.
2. **The smallest glyph of a formula.** Measure the height of each formula's smallest glyph against a threshold of
   its own. This is aimed at the 7 script-size complaints, and is its own pre-registered change, re-checked on these 94
   renders.
3. **Maybe a lower threshold for lone numbers and tick labels,** which read fine at 16 to 18. This is only worth doing
   if 2 is done, and also as a pre-registered change of its own.
