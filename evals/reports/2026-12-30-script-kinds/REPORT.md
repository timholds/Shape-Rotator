# Re-check: a limit of their own for plain sub- and superscripts

The change is in 5933a7f, with PLAN.md and compare.py, pushed before any run. The 94 renders of the last two re-checks
were checked twice with the changed checker:
- the **first run**, with the shared TeX cache as the last run left it (old sidecars only), so each of the 499
  formulas it measures was compiled again;
- the **second run**, with the 499 new sidecars. Its reports are the ones in this directory.

The **reference** is the committed reports of `2026-12-30-glyph-size`. `compare.txt` has all the measures. No render
was judged again: the verdicts are that run's `review/verdicts.tsv`.

## Results

| measure | prediction | result | |
|---|---|---|---|
| defects, timelines or keyframe counts different from the reference | 0 | 0 of 94 | held |
| checker errors, `tex_unread` (both runs) | 0 | 0, 0 | held |
| first-run warnings different from the second run's | 0 | 0 | held |
| warnings with no reference group | 0 | 0 | held |
| reference groups at normal size, or of `Text`, changed | 0 | 0 | held |
| dropped script groups not explained | 0 | 0 of 97 | held |
| of the 85 judged groups, still warned | the 42 listed | those 42, and G118 | one more; the classifier is right (below) |
| judged small or mixed, and no longer warned | 0 | 0 | held |
| judged small, of those still warned and judged | 28 of 41 (0.68) | 28 of 42 (0.67) | in-sample |
| critic complaints warned (of 22) | 13 | 13: the 14 of the last run, less svd Part4's captions | held |
| renders with a warning | 67 → 63, the four listed | 67 → 63, those four | held |
| median overhead, second run | within 1 point of 20.0% | 21.3% | not met by 0.3; not falsified (> 3). A paired check finds no added cost (below) |
| first run's excess over the second | about 240 s | 332 s | in a session about 1.5 times slower |

The classifier does what the review did by eye: of the 85 judged groups it keeps every one judged small or mixed and
drops 42 of the 54 judged fine. Nothing but tiny_text warnings changed. An install with the old sidecars gets the same
warnings as one with the new.

## Parity and cost

All 94 renders give the same defects, text timelines and keyframe counts as the reference. No run had a checker error.
`tex_unread` is 0 in both runs, so every glyph was found at its place in its SVG. The first run and the second give the
same warnings in every report.

| run | median overhead | check, total | render, total |
|---|---|---|---|
| reference, as recorded in an earlier session | 20.0% | 311 s | 1586 s |
| second run | 21.3% | 475 s | 2321 s |
| first run | 30.3% | 807 s | 2750 s |

This session ran the same renders about 1.5 times slower than the last one, checks and rendering alike. I did not find
out why. So the 1.3 points between the second run and the reference compare two sessions, as the plan warned.

**Post hoc, a paired check.** Every sixth render (16) was run with both checkers, the one at 79717e8 and this one, in
one queue of four, so that both met the same load.

| checker | median overhead | check, total |
|---|---|---|
| 79717e8 | 22.2% | 100.2 s |
| this one | 20.7% | 95.5 s |

The new checker's share was the lower in 15 of the 16 pairs. The change adds no cost that this can measure.

The first run's 332 s over the second are the one-time cost of compiling 499 formulas again, about 0.7 s each in this
session. A cache filled by the last checker pays it once.

## Groups

The second run gives 131 warnings in 63 renders:

| kind | warnings | limit |
|---|---|---|
| at normal size, or not TeX | 50 | 18, or 17 for a number on its own |
| script: a plain sub- or superscript | 41 | 14 |
| fraction: stacked, at script size or below | 36 | 18 |
| nested: a script on a script | 4 | 18 |

- Every warning has a reference group of the same class, nominal size and drawn size in its scene.
- All 50 reference groups at normal size or of `Text` are warned as before, with the same counts.
- Of the 178 reference script groups, 81 are still warned and 97 are not. All 97 are at script size and drawn at 14 or
  more.
- 10 of the 81 have fewer members than before: the members with only plain scripts left. For example, in
  mse_vs_mae the MAE and MSE lines, which have a `\tfrac1n`, stay, and the max-error line, which has only `\|r\|_\infty`
  and `\max_i`, goes.

## The review, joined

The 85 distinct groups the last review judged, by its verdict and by what the checker does with them now:

| verdict | no longer warned | script (< 14) | fraction | nested |
|---|---|---|---|---|
| small, 28 | 0 | 10 | 15 | 3 |
| mixed, 2 | 0 | 2 | 0 | 0 |
| fine, 54 | 42 | 10 | 2 | 0 |
| not judged, 1 | 0 | 1 | 0 | 0 |

- **Nothing judged small or mixed was dropped.**
- **The 42 dropped were all judged fine.** They are plain scripts drawn like Text at 14.3 to 17.1.
- **The two "fine" groups kept as fractions** are both cases where the verdict was about other text:
  - *G46* has a column of `\tfrac12` off-frame, as the plan said. Its "fine" was for the part in view.
  - *G118* was not predicted. The review judged four lines with subscripts (`z_1 = w_1 x = ...`), which are no longer
    warned. Two other formulas in the same scene, at the same size, appear later: `L = \tfrac{1}{2}(\hat{y} - y)^2` and
    `= \tfrac{1}{2}(-1 - 1)^2 = 2`. The reference warning covered them without naming them, so the review never saw
    them. Looked at now (`review/G118_fractions.png`): the 1 and 2 of the fraction are visibly smaller than the digits
    beside them and take a strain at 1×. I would judge them small. That look was post hoc and not blind.
- **The 10 "fine" groups kept as scripts** are the cost of putting the limit at 14: G74 and G176 at 13.3, and eight
  groups at 12.4, all labels with a one-character index, which the review called fine, "just".
- **Kind labels.** The plan listed seven groups as nested. Four of them come out as fraction: G04, G132, G138 and
  G141. Their 5 pt glyphs are inside a `\tfrac` (`\tfrac{2^2}{4}`, `\tfrac{\partial L}{\partial w_1}`), so they are
  stacked. The label is right and the plan's was loose. They are warned either way.

Of the 42 groups still warned and judged, 28 were judged small (0.67; 0.71 with mixed), against 0.33 before. This is
in-sample: 14 was chosen from these verdicts.

## Critic recall

13 of the 22 complaints are warned, against 14 before.
- All 7 warned before the glyph measure, and all 6 it added for a `\tfrac` or an exponent, are still warned.
- The one lost is svd Part4's captions, as predicted. The critic called those `Tex` captions at 30 small. The last
  checker warned on them only for their subscripts, drawn like 14.3. The captions themselves draw like Text at 20.4.

## Renders warned

67 → 63 of 94. The four that lose their warning are the four predicted, each with only script groups judged fine.

Of the 63, 37 have a group at normal size or not TeX. The other 26 have script groups only. In 24 of those a group was
judged small or mixed. The two left are svd Part1/01 and svd Part4/01, whose groups at 12.4 and 13.3 were judged fine.

## Deviations

- **The first attempt at the first run did not start:** its command used a timing program this container does not
  have. Nothing ran and nothing was written. It was started again as planned.
- **Two post hoc checks,** both reported above: the paired timing on 16 renders, and the look at G118's fractions.
- **compare.py is as committed in 5933a7f.**

## What this does not show

- **Whether 14 is right.** It was set from the review it is scored against. Ten groups judged fine stay warned, and
  the last report had suggested about 12 for a one-character index. One limit at 14 is the simpler rule and errs
  towards warning.
- **Whether 18 is enough for a small fraction.** One critic complaint says no: wagon Part2's `\tfrac` "1/30" in a
  formula at 38 draws like 18.1 and is not warned. scene.md tells authors to avoid `\tfrac` first and gives 38 only
  as the fallback.
- **Whether scene authors, given these warnings and the new prompt line, make formulas that read.**

All three need renders this checker has not seen.

## What follows

1. **The change stays.**
2. **No more tuning of this warning on these 94 renders.** Three rounds have gone into it, and every remaining question
   is out-of-sample.
3. **The next evidence should come from a pipeline run:** review its tiny_text groups blind to kind, and see whether
   authors act on the warnings. That run is also where the open questions of the harder-prompts report belong: the
   critic with the text timeline, and cost.
