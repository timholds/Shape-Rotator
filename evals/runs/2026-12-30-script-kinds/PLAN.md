# A limit of their own for plain sub- and superscripts: plan

Committed with the change and before the changed checker runs on any of the renders below. It is the step that
`2026-12-30-glyph-size/REPORT.md` says follows from its review.

## Why

The last change measured a formula by its smallest glyph and held every glyph to 18, as Text draws it. Its review judged
the 85 distinct script-size groups the check then warned on:

| kind of group | judged small | mixed | fine | not judged |
|---|---|---|---|---|
| a fraction set at script size (a `\tfrac`), or a script on a script (5 pt): 18 groups | 18 | 0 | 0 | 0 |
| a plain sub- or superscript (7 pt): 67 groups | 10 | 2 | 54 | 1 |

So 0.33 of the groups were judged small, against a prediction of at least 0.5. The plan for that run said what follows
from a low share: a script glyph reads at a smaller size than a normal one, and scripts get a limit of their own. The
table says more. It is the plain index or exponent that reads small, beside a full-size base. The digits of a `\tfrac`
are the same 7 pt, and all read small, at every drawn size seen (13.3 to 17.1).

One group, G46, is counted with the plain scripts: the part of it in view is one, and was judged fine. It also holds a
column of `\tfrac12` that is off-frame.

By drawn size, every plain-script group at 14.3 or more was judged fine (43 groups, and G46). At 13.3 they were mixed
(1 small, 2 mixed, 2 fine, 1 not judged). At 12.4 or less, 9 were judged small and 8 fine.

## The change

**1. Each small TeX glyph has a kind, and the kind sets its limit.**

| kind | what it is | limit, as Text draws it | formula `font_size` it needs |
|---|---|---|---|
| script | a plain sub- or superscript: set at about 0.7 of the normal size, and not stacked | `MIN_SCRIPT_SIZE = 14` | 30 |
| fraction | at script size or below, and stacked: a `\tfrac`, a `\frac` in a line of text or a matrix, a root in a script | 18, as before | 38 |
| nested | below script size: a script on a script (5 pt) | 18, as before | 53 |
| sized | a smaller text size, such as `\small` (9 pt) | 18, as before | 30 for `\small` |
| (none) | at the normal size, or not TeX | 18 (17 for a number on its own), as before | 27 |

- *Stacked* is read from the DVI. TeX builds a fraction as one box holding numerator, bar and denominator, and a root as
  one box holding bar and radicand. Each box is a `push` ... `pop` in the DVI. A character is stacked if a box that
  holds it, at any depth, has a rule of its own and holds no character above script size. So the digits of a `\tfrac`
  are stacked. The index in a display `\frac{\partial L}{\partial w_1}` is not: its box also holds full-size letters.
  The extension font (big delimiters, root signs, operators) is set at one size everywhere and does not count as full
  size.
- A formula is measured by the glyph smallest *against its limit*. Before, it was the smallest glyph. The drawn size
  reported can differ between the two only for a formula that mixes a plain script with text at 8 or 9 pt, where the
  larger glyph is now the one further below its limit. None is expected in these renders; measure 4 would show one.
- Kind is a property of each glyph in the formula, not of its font: the 7 pt digits of a `\tfrac` and of an exponent
  are the same font. So a glyph's tag now also holds its place among the SVG's glyphs, and the sidecar holds which
  places are stacked. If a mobject's glyphs are not in the SVG's order, the glyph is held to 18 and its formula counted
  in `tex_unread`.
- The sidecar has a new name, `<hash>.glyphs.json`. The shared cache never replaces a file, so a new format needs a
  new name. A cache filled by the last checker holds `<hash>.fonts.json` files, which are now neither read nor
  shared: each such formula is compiled again, once, as in the last cold run.
- A warning names the kind and the limit. Groups are keyed by (class, nominal size, drawn size, kind). For example:
  - `MathTex('x^2') has font size 24.0; its glyphs that TeX set at 7 pt of 10 (script size) draw like Text at 11.4
    (< 14, for a sub- or superscript)`
  - `MathTex('\\tfrac{1}{2}x') has font size 36.0; its glyphs that TeX set at 7 pt of 10 (a fraction or root at script
    size, such as a \tfrac) draw like Text at 17.1 (< 18)`

**2. The scene prompt says the same.** scene.md said a formula with scripts or a `\tfrac` needs about 38 throughout.
It now says an index or exponent reads in a formula at 30 or more; that a small fraction or a script on a script does
not, and to write `\dfrac` or `a/b`, and `\exp(z_i)`, or else give the formula 38 or 53. Each rewrite and each size
it names was checked to pass, `\dfrac` in a matrix and in a line of `Tex` too.

Nothing else in the checker changes: no defect kind, no other threshold, not the text timeline.

**Where 14 comes from.** From the review above, so it is in-sample, as 17 was for lone numbers. Any value above 13.3
and up to 14.3 splits the judged groups the same way. This re-check cannot test it. Out-of-sample evidence must come
from the review of a later run.

## What the re-check can test

- **The classifier.** The review read by eye which groups hold a `\tfrac`. The checker now decides that from the DVI.
  The 42 groups listed below should stay warned and the other 43 should not.
- **Parity.** Nothing but tiny_text warnings may change.
- **The upgrade path.** A cache of old sidecars, as any existing install has, must give the same warnings as a cache of
  new ones, with no checker errors.
- **Cost.**

## Renders

The same 94 renders as the last two re-checks, listed in `jobs.txt`.

- **Reference:** the last run's committed reports (`2026-12-30-glyph-size`, its warm run), made by the checker this
  change starts from. They are not made again. Their timings are from an earlier session on this container.
- **First run:** the changed checker, with the shared TeX cache as the last run left it: 796 formulas, 499 of them with
  an old sidecar and none with a new one. (The unit tests of this change wrote 33 new sidecars into the cache. They are
  deleted before this run.) Into scratch space.
- **Second run:** the changed checker again, into this directory. Every sidecar now exists. These are the reports
  committed, and the run the measures use except where a measure names the first run.

Run from `evals/runs`, with `xargs -P 4` as before:

```bash
xargs -P 4 -L 1 sh -c 'mkdir -p "$1" && python ../render_check.py "$0" --out "$1" > "$1/../render.log" 2>&1' < 2026-12-30-script-kinds/jobs.txt
```

## Measures

`compare.py` computes them all. No render is judged again: the verdicts are the last run's (`review/verdicts.tsv`).

1. **Parity.** Against the reference: every defect (kind, first time, first call site, last time, detail), every
   scene's text timeline and keyframe count; `checker_errors` and `tex_unread` in both runs.
2. **Overhead.** The median of `check_overhead_s / render_wall_s`, both runs, beside the reference's as recorded; and
   the first run's total excess over the second.
3. **The two routes agree.** Every warning of the first run (each formula compiled again) equals the second run's (from
   the sidecar).
4. **Groups against the reference's.**
   - Every warning now must have a reference group of the same class, nominal size and drawn size in its scene.
   - Every reference group at normal size, or of `Text`, must be warned as before, with the same count.
   - Every reference script group no longer warned must be at script size and drawn at 14 or more.
5. **The review, joined.** For each of the 85 judged groups: is it still warned, and as which kind? A group is still
   warned if its scene has a warning of the same class, nominal size and drawn size.
6. **Critic recall.** The 22 critic complaints about small text, judged against the warnings listed, as before.
7. **Renders warned,** reference and now; and of those warned now, how many have only script groups none of which was
   judged small or mixed.

## Predictions

| | prediction | falsified if |
|---|---|---|
| defects, timelines or keyframe counts different from the reference | 0 | any |
| checker errors, `tex_unread` (both runs) | 0 | any |
| first-run warnings different from the second run's | 0 | any |
| warnings with no reference group | 0 | any |
| reference groups at normal size, or of `Text`, changed | 0 | any |
| dropped script groups not explained | 0 | any |
| of the 85 judged groups, still warned | the 42 below | any other set |
| judged small or mixed, and no longer warned | 0 | any |
| judged small, of those still warned and judged | 28 of 41 (0.68; 0.73 with mixed) | – (in-sample) |
| critic complaints warned (of 22) | 13: the 14 of the last run, less svd Part4's captions | any other lost |
| renders with a warning | 67 → 63 | another count, or other renders |
| median overhead, second run | within 1 point of the last warm run's 20.0% | more than 3 points higher |
| first run's excess over the second, in total | about the last cold run's 240 s | – |

**The 42 predicted to stay warned** (ids from `2026-12-30-glyph-size/compare.txt`, section 7):
- as *fraction*, 12: G26, G46, G47, G57, G62, G94, G101, G102, G147, G170, G172, G175. All were judged small but G46,
  whose `\tfrac12` column is off-frame: its "fine" was for the part in view.
- as *nested*, 7: G04, G104, G107, G111, G132, G138, G141. All judged small.
- as *script*, drawn below 14, 23:
  - judged small, 10: G64, G70, G103, G106, G110, G131, G144, G145, G149, G166;
  - mixed, 2: G63, G105;
  - not judged, 1: G28;
  - fine, 10: G74, G176 (13.3); G117, G120, G128, G140, G164, G167, G169, G173 (12.4).

**The 4 renders predicted to lose their warning:** e2e/softmax_temperature/Part4/01, harder/gradient_steepest_3d/Part4/01
and /03, harder/pagerank_small_web/Part4/01. Each has only script groups, all judged fine and drawn at 14 or more.

**svd Part4's captions:** the critic called these `Tex` captions at 30 small. The last checker warned on them only for
their subscripts, drawn like Text at 14.3. That warning goes, and the complaint is no longer warned. The captions
themselves draw like Text at 20.4.

## What follows

- **All of it holds:** the change stays.
- **A judged group is kept or dropped against the list:** each is looked at. Either the review missed a `\tfrac` in a
  group it judged on its first text, which is recorded, or the classifier is wrong, which is fixed before anything
  else.
- **Any difference between the two runs, any checker error, any `tex_unread`:** the sidecar, the recompile or the
  glyph order is wrong, and that is fixed before anything else.
- **Not measured here:**
  - whether 14 is right. Ten groups judged fine stay warned and none judged small is dropped, by construction;
  - whether scene agents, given these warnings and the new prompt line, make formulas whose scripts read. Both need
    pipeline runs, with the tiny_text groups of the new renders reviewed.
