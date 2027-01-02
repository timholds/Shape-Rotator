# Re-check: tiny_text by a formula's smallest glyph, and 17 for a lone number

The change is in 897ab35, with PLAN.md. compare.py was committed in f9da141, before any results. The 94 renders of
the last re-check were checked three times:
- the **reference**: the checker at da6e9b4;
- **cold**: this checker with no font sidecars, so each formula's fonts come from its DVI, compiled again;
- **warm**: this checker with the 499 sidecars the cold run published. The warm reports are the ones in this directory.

`compare.txt` has measures 1 to 7. `review/` has the review pages (R01–R15), the verdicts (`verdicts.tsv`) and crops
of four groups' other texts (`other_texts.jpg`).

## Results

| measure | prediction | result | |
|---|---|---|---|
| defects, timelines or keyframe counts different from the reference | 0 | 0 of 94 | held |
| checker errors, `tex_unread` (cold and warm) | 0 | 0, 0 | held |
| median overhead, warm | within 1 point of the reference | 20.0% against 19.2% | held |
| cold run's excess over warm, in total | under 10 min of CPU | 240 s | held |
| cold warnings different from warm | 0 | 0 | held |
| base groups with no reference group within 0.1 | 0 | 0 | held |
| dropped groups not explained | 0 | 0, after a direct check of one | held |
| dropped groups judged small in the last review | 0 | 8 by the letter; 0 of those no longer warned | wrongly worded; see below |
| script-size complaints warned (of 7) | ≥ 5 | 6 | held |
| complaints warned by the reference and not now (of 7) | 0 | 0 | held |
| complaints warned (of 22) | ≥ 12 | 14 (13 where the warning's reason is the complaint's) | held |
| renders with a tiny_text warning, reference → warm | rises | 46 → 67 | held |
| script groups judged small | ≥ 0.5 of distinct groups | 28 of 84 (0.33); with mixed, 30 (0.36) | not met, not falsified (< 0.3) |

Parity holds. Recall rose from 7 to 13 of the 22 critic complaints, and none was lost. Precision is the weak part: a
third of the new script groups were judged small. That third is almost exactly the formulas with a script-size
fraction (`\tfrac`) or 5 pt glyphs: all 18 of them were judged small. Plain sub- and superscripts were judged small in
10 of 67 groups.

## Parity and cost

All 94 renders give the same defects, text timelines and keyframe counts as the reference. No run had a checker error,
and every formula's fonts were read: `tex_unread` is 0, cold and warm.

| run | median overhead | check, total | render, total |
|---|---|---|---|
| reference | 19.2% | 302 s | 1640 s |
| warm | 20.0% | 311 s | 1586 s |
| cold | 29.9% | 551 s | 1875 s |

Reading fonts from the sidecars costs 0.8 points. The cold run's 240 s are the one-time cost of compiling 499
formulas again for their DVI, about 0.5 s each. A cache seeded before this change pays it once. The two routes agree:
cold and warm give the same warnings in every report.

## Groups

A warning's group is (class, nominal size, drawn size).
- **Script groups:** 178, in 53 renders. In 85 groups, the same group repeated across renders of one scene is
  counted once.
- **Base groups:** each matches a reference group of the same class and size, at the same drawn size.
  - 12 matched groups have fewer members. These are the members that moved to script groups or were lone numbers. An
    example is backprop Part1's 9 MathTex at 26, which became 3: `h_1`, `h_2` and `w_1 = 0.5` are now in a script
    group, and the values are no longer warned.
- **Dropped reference groups:** 19. All are explained by the plan's two rules.
  - *Now script groups, still warned at a smaller drawn size:* G01, G02, G33, G34, G35, G39, G42, G46, G59 and P09.
    The `z_i` of G26 and the `A e_1` and `A e_2` of G60 moved the same way.
  - *Lone numbers at 17.7, no longer warned:* G24, G27, G29, G31 and G54. Also the numbers of G26, G28 and G30, and
    the 71.6° of G60.
  - **svd Part1 (G60):** compare.py marked it unexplained. Its `A e_1` and `A e_2` did not appear by name in any script
    group. Checked directly: the script group (MathTex at 26, drawn like 12.4) spans 3.0 s to 26.1 s, which includes
    the keyframes where the `A e` labels are on screen. Its detail names only the texts of its worst keyframe, which
    are `e_1` and `e_2`.

The row "dropped groups judged small in the last review: 0" is falsified as written. Eight dropped groups were judged
small: G01, G02, G33, G34, G35, G39, G42 and G59. All eight are formula groups that moved to script groups and are
still warned, now at a smaller drawn size. The row was meant to check the lone-number limit of 17. That reading holds:
every group the change stopped warning was judged fine in the last review. G28 and G30 were judged mixed then because of
their `z_i` row label, which is warned now as G106. The row should have said "groups no longer warned". 17 was set from
the last review, so this checks consistency only. It is not out-of-sample evidence.

## Critic recall

These are the 22 critic complaints about small text from the last review. A complaint counts as warned when the warm run
warns on the text it names, in the render it is about.

| | complaints | where |
|---|---|---|
| warned before and now | 7 | dice Part1's 1/6; momentum Part1 render 02's "−η∇f"; momentum Part4's "∝ κ"; gradient Part1's "y" (the complaint is mostly about contrast); pendulum Part4's "θ₀ in radians" (17.7 → 12.4); wagon Part4 render 02's ticks and its 60° and 132° (MathTex at 24, 16.3 < 17); backprop Part3's "dL/dw₁ = −8" tag (before, only its "−8"; now its `\tfrac`, at 8.8) |
| newly warned: script size | 6 | `\tfrac` in determinant Part3 (16.2), momentum Part2 (17.1), gradient Part1 (14.9), svd Part2 (13.3) and svd Part3 (16.2); softmax Part1's exponents (13.3) |
| newly warned: another reason | 1 | svd Part4's `Tex` captions, for their subscripts (14.3). The complaint is that the captions are smaller than the `Text` caption, and the review judged the subscripts fine. |
| not warned | 8 | wagon Part2's "1/30" (`\tfrac` in MathTex at 38, which draws like 18.1); `Tex` captions in momentum Parts 1, 3 and 4 and pendulum Part2; wagon Part2's per-second lines; wagon Part3's table (MathTex at 30); wagon Part4 render 02's `DecimalNumber` readout at 28 |

The one script-size complaint missed is at the edge. A `\tfrac` at 38 draws like 18.1, just over the limit. That is
the "about 38" that scene.md now gives, and the critic still measured its digits at 7 to 8 px. The other seven not
warned are about relative size, as before: TeX next to `Text`, both above the limit.

## Review

Each of the 85 distinct groups was judged on its review page, at 1×, as a viewer at 854×480 sees it. The judgement is
about its smallest glyphs, with the plan's criteria. The verdicts and a note for each are in `review/verdicts.tsv`.

| judged | distinct groups | |
|---|---|---|
| small | 28 | G04, G26, G47, G57, G62, G64, G70, G94, G101, G102, G103, G104, G106, G107, G110, G111, G131, G132, G138, G141, G144, G145, G147, G149, G166, G170, G172, G175 |
| mixed | 2 | G63: "best L₁" and "best L₂" read, "best L∞" does not; G105: "p_mat" reads, the exponents of "e^{2.0} + e^{1.0} + …" do not |
| fine | 54 | the rest |
| not judged | 1 | G28: its script, the λᵢ of "1 − ηλᵢ", is past the right edge of the frame. The checker reports that as text_offframe. |

What separates them is the kind of script, not the drawn size:

| smallest glyphs | small | mixed | fine | not judged |
|---|---|---|---|---|
| in a `\tfrac`, or at 5 pt (a script of a script, or a script in a `\tfrac`) | 18 | 0 | 0 | 0 |
| a plain sub- or superscript at 7 pt | 10 | 2 | 54 | 1 |

- **Script-size fractions do not read, even at 36.** Momentum Part2's `\tfrac{1}{2}` at 36 draws like 17.1, and its
  digits are half the height of the 1 and 2 beside them. The same holds for diagonalizable's `\tfrac12` matrix entry,
  at 32. Add the critic's 1/30 at 38, and a `\tfrac` reads small at every size these scenes used.
- **One-character indices and marks read, down to about 12.** Examples: the 1 of `h_1`, `w_1` or `e_1`, transpose
  marks, squares and primes. Labels at 26 (12.4) read "just". Formulas at 30 to 36 (14.3 to 17.1) read easily.
- **The 10 plain groups judged small** are of three kinds:
  - formulas small as a whole: `z_i` labels at 26, "θ₀ in radians" at 26, "f_x = 0.9" at 26 on the dome, and
    backprop's formulas at 24 to 25. Their normal-size glyphs draw below 18 too, and these groups were warned before.
  - the ∞ of `L_∞` at 26 to 28;
  - numbers carried as exponents at 28 (softmax Part1's `e^{2.0}`, inside G105). At 36, the same kind of exponent read
    (G112, G113, G116).

Every one of the 21 renders that gained a warning gained a real problem with it, except three. 18 have a group judged
small or mixed. Three are warned only by groups judged fine: gradient Part4 renders 01 and 03, and svd Part4. No render
lost its warning.

## Deviations from the plan

- **Review pages.** The plan said each group would be judged "on its keyframe at 480p with a ×3 crop". The pages show
  instead a crop of the group's first named text at 1×, with a margin of the frame, above the same at ×2.
  - *Why:* pages of whole keyframes were scaled down when viewed, so the 1× view was not seen at 1×.
  - *Cost:* the criterion "smaller than text in the same role in the scene" could only be judged where that text was
    in the crop, or from the scene's other groups.
- **Multi-text groups (36 of 85)** were judged on their first text. Their other texts were read from compare.txt.
  Four whose kind differs from the first were cropped and looked at: G27, G63, G105 and G112. This turned G63 and G105
  into mixed.
- **Siblings.** The plan said "a group repeated across renders of one scene is judged once". compare.py's first
  version took this to mean renders 01 and 02 of a part only. It was widened to cover the arms of a v2set prompt as
  well (baseline, A, B, A2, B2), which gives 85 distinct groups rather than 156.
- **Changes to compare.py after the results.** Only the review section changed: the page layout, the sibling rule,
  and the removal of the per-group sheet. Measures 1 to 6 are computed as committed in f9da141.

## Also seen

- **Groups split by font size.** A MathTex split into parts by substring gives each part its own nominal font size,
  taken from its height. So one formula can make several groups at the same drawn size. Softmax Part4's exponent
  `(2.0 − 1.0)/T` gives three: G113, G114 and G115, at 25.1, 30.9 and 25.2.
- **Names after a Transform.** A transformed mobject is still named by its own TeX, while its glyphs are now the
  target's. In softmax Part4, "SingleStringMathTex('-') has font size 30.9" draws like 17.1 because it now carries an
  exponent. The drawn size is right. The name and nominal size describe what the mobject was.

## What follows

1. **Both changes stay.**
   - Parity and cost hold.
   - Recall almost doubled with nothing lost: 7 to 13 of 22 complaints.
   - Every fraction or 5 pt group the change added is a real problem.

   The plan's rule for "≥ 0.5" is not met. Its rule for "< 0.3" (the measure stays, and scripts get a threshold of
   their own) is not reached either. The result points to the second, for plain scripts only.
2. **A threshold by kind of script, as a pre-registered change with its own re-check.** The two kinds could be told
   apart in the DVI:
   - a glyph in a script-size fraction has a fraction rule just above or below it;
   - a plain index is a short run of script-size glyphs.

   This review suggests:
   - keep 18 for fractions and 5 pt glyphs;
   - lower the limit to about 12 for a one-character index or mark;
   - leave multi-character scripts, such as numbers in exponents, in between.

   These numbers come from this review, so they are in-sample. The test must be on renders it has not seen: the next
   pipeline run.
3. **The scene prompt.** scene.md says a formula with scripts or `\tfrac` needs "about 38". That is right for indices
   and wrong for `\tfrac`, which read small at 36 and 38. The prompt should say: use `\frac`, or a plain `a/b`, in a
   formula of normal size, and keep `\tfrac` out of anything meant to be read. That is a prompt change, which is
   measured only by later runs.
4. **Not measured here:** whether scene agents, given these warnings, write formulas whose scripts read. That needs
   pipeline runs. The critic re-test with the text timeline is still open.
