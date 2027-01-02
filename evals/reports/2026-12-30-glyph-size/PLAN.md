# tiny_text by a formula's smallest glyph, and a lower threshold for a lone number: plan

Committed with both changes and before the changed checker runs on any of the renders below. These are next steps 2 and
3 in `2026-12-30-text-timeline-tex-size/REPORT.md`.

## The changes

**1. A formula is as small as its smallest glyph.**
- *The problem.* tiny_text measured a TeX mobject by its `font_size`, the size of its normal glyphs. TeX sets sub- and
  superscripts and `\tfrac` at 7 pt of 10, and second-order scripts at 5. So a formula at 34 passes, drawn like Text at
  23.1, while its `\tfrac` digits draw like Text at 16.2. Of the 22 critic complaints about small text in the last
  review, 7 were about such parts, and the check warned on none of them.
- *The measure.* ManimCE scales a formula's SVG as a whole, so a glyph TeX set at `pt` draws at `pt / 10` of the
  formula's size. (On `2^2` the drawn heights are in ratio 0.698.) dvisvgm names each glyph `g<font>-<code>` but not
  the font or its size; those are in the DVI. So:
  - Each glyph is tagged, as its mobject is made, with its SVG, font index, code, size per `font_size` point and point
    count. The tag survives copies and the split of a `MathTex` into parts.
  - A `Transform` hands each member the tag of the shape it ends up with: a plain `Transform(eq1, eq2)` leaves `eq1`
    showing `eq2`'s glyphs.
  - A glyph reshaped another way, such as by `become`, is caught by its point count or proportions. It is then measured
    as unknown.
  - The fonts are read from the DVI, which the checker now keeps (`config.no_latex_cleanup`). A formula from the shared
    TeX cache has no DVI, so its `.tex` is compiled again, once, and the fonts are saved beside the SVG as
    `<hash>.fonts.json`, which the cache shares like the SVG.
- *The check.* A TeX mobject (SingleStringMathTex, DecimalNumber and their subclasses) draws like Text at the smallest
  of its glyphs' `size × pt / 10 × TEX_SCALE`. Fraction and root bars are not glyphs. The degree ring and the prime
  (`cmsy` 14 and 48) are small by design and are skipped. Where any glyph is unknown, the mobject's own size, as before,
  is also counted, so the measure is never laxer than the old one. The threshold stays `MIN_FONT_SIZE = 18`, a priori:
  a script digit drawn like Text at 15 is as hard to read as a Text digit at 15.
- *The report.* A warning names the TeX size of its smallest glyphs when it is below 10 pt, for example: "MathTex('x^2')
  has font size 24.0; its smallest glyphs, which TeX set at 7 pt of 10 (script size: a sub- or superscript, or a
  \tfrac), draw like Text at 11.4 (< 18)". Groups are keyed by (class, nominal size, drawn size). Each scene report
  gets `tex_unread`, the number of formulas whose fonts could not be read. Tagging time counts as check overhead, and a
  tagging error as a checker error.

**2. A number on its own may be smaller.**
- *The problem.* In the last review, isolated numbers and tick labels drawn like Text at 16 to 18 read fine, while
  running text and parts of formulas at that size did not.
- *The check.* A lone number is held to `MIN_NUMBER_SIZE = 17`. A lone number is a DecimalNumber or Integer, or a text
  that is only a number: a sign, digits, a decimal point, a degree sign or a percent sign at most. A part of a formula
  is not a lone number.
- *Where 17 comes from.* It was set from that same review, so it is in-sample, and this re-check cannot test it. It
  un-warns the number groups drawn like Text at 17.7, which were all judged fine. Of those at 16.3, 5 were judged fine
  and 1 small (wagon Part4's ticks), and they stay warned. Out-of-sample evidence must come from later runs.

**3. The scene prompt.** scene.md now says that a formula with scripts or `\tfrac` needs about 38 throughout, and
that a number on its own may go down to about 26 in TeX. That affects later runs only and is not measured here.

Nothing else in the checker changes: no defect kind, threshold or frame bound, and not the text timeline.

## Renders

The same 94 renders as the last re-check, listed in `jobs.txt`:
- the 28 renders of the checker-v2 validation;
- the 32 renders of the e2e run;
- the 34 renders of the harder run.

Each is checked three times, in this order, with `xargs -P 4` as before:
1. **Reference:** the checker at da6e9b4 (`render_check.py` and `layout_checks.py` from that commit), into scratch
   space.
2. **Cold:** the changed checker, with the shared TeX cache as the reference left it. So every cached formula it
   measures has no sidecar yet and is compiled again. Into scratch space.
3. **Warm:** the changed checker again, into this directory. Every sidecar now exists. These are the reports
   committed and the run the measures use, except where a measure names the cold run.

Run from `evals/runs`:

```bash
xargs -P 4 -L 1 sh -c 'mkdir -p "$1" && python ../render_check.py "$0" --out "$1" > "$1/../render.log" 2>&1' < 2026-12-30-glyph-size/jobs.txt
```

## Measures

`compare.py` computes 1 to 6 and makes the review sheets for 7.

1. **Parity.** Against the reference:
   - every defect, by kind, first time, first call site, last time and detail;
   - every scene's text timeline and keyframe count;
   - `checker_errors`, and `tex_unread`, in the cold and warm runs.
2. **Overhead.** The median of `check_overhead_s / render_wall_s`, warm and cold against the reference. Also the cold
   run's total excess over the warm run: the one-time cost of compiling the cache's formulas again.
3. **The two routes agree.** Every warning of the cold run (fonts from the DVI) must equal the warm run's (fonts from
   the sidecar).
4. **Groups, classed.** A warning's group is (class, nominal size, drawn size), and its TeX size is in its detail.
   - *Script groups:* new groups whose smallest glyphs are below 10 pt.
   - *Base groups:* new groups at 10 pt, or of `Text`. Each should match a reference group of the same class and
     nominal size, at the same drawn size within 0.1.
   - *Dropped:* reference groups with no base group now. Each must be either a lone-number group drawn like Text at 17
     to 18 (its class is DecimalNumber or Integer, or every text it names is a number), or a formula group whose
     texts all now have scripts, and so moved to a script group of the same class and size.
5. **Critic recall.** The 22 critic complaints about small text from the last review. For each, does the warm run warn
   on the text it names, in the render it is about? It is judged from the warnings listed, as before. Where a group's
   list of names is cut, the named text is measured directly.
6. **Renders warned:** renders with a tiny_text warning, reference and warm.
7. **Review.** Each script group, judged on its keyframe at 480p with a ×3 crop, as in the last review. The judgement
   is about its smallest glyphs:
   - **small:** a viewer at 854×480 has to strain to read them, or they are visibly smaller than text in the same role
     in the scene;
   - **fine:** they read easily at that size;
   - **mixed:** for a group of several texts, some of each.

   A group repeated across renders of one scene is judged once. Dropped groups are not judged again: each is listed
   with its judgement from the last review.

## Predictions

| | prediction | falsified if |
|---|---|---|
| defects, timelines or keyframe counts different from the reference | 0 | any |
| checker errors, `tex_unread` (cold and warm) | 0 | any |
| median overhead, warm | within 1 point of the reference | more than 3 points higher |
| cold run's excess over warm, in total | under 10 minutes of CPU | – |
| cold warnings different from warm | 0 | any |
| base groups with no reference group within 0.1 | 0 | any |
| dropped groups not explained as above | 0 | any |
| dropped groups judged small in the last review | 0 | any (17 was set from that review, so this checks consistency only) |
| script-size complaints warned (of 7) | ≥ 5 | ≤ 3 |
| complaints warned by the reference and not now (of 7) | 0 | any |
| complaints warned (of 22) | ≥ 12 | ≤ 9 |
| renders with a tiny_text warning, reference → warm | rises | – |
| script groups judged small | ≥ 0.5 of distinct groups | < 0.3 |

## What follows

- **Parity, and script groups judged small ≥ 0.5:** both changes stay.
- **Script groups judged small < 0.3:** the measure stays: it is what is drawn. But it would mean a script glyph reads
  at a smaller size than a normal one, and scripts get a threshold of their own, as a separate change with its own
  re-check.
- **Script-size complaints warned ≤ 3:** the formulas the critic complained about are drawn larger than 38, and 18 is
  not where these complaints start. The review would show which.
- **Any cold–warm difference:** the sidecar or the recompile is wrong, and that is fixed before anything else.
- **Not measured here: whether scene agents, given these warnings and the new prompt line, make formulas whose scripts
  read.** That needs pipeline runs.
