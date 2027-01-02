# Right times in the critic's text list: plan

Committed with the change, before the changed checker runs on any recorded render.

## Why

`render_check` gives the critic a list of the text on screen, with times. It noted the text only at the end of each
play, so a caption that fades in as a long play starts was listed from that play's end. In the beyond-maths run
([../2026-12-30-beyond-math/REPORT.md](../2026-12-30-beyond-math/REPORT.md), finding 3) seven captions of the engine
video were listed 2.3 to 7.6 s late, and the critic's one serious issue on that video rested on those times and was
false.

## The change

1. **Text is noted during a play as well.** The checker already samples each play about three times a second of video.
   It now notes the text at each sample as well as at the end of each play. A text's times run from the first of these
   that has it to the last, a fade still under way included.
2. **A still wait dates its text from its start.** ManimCE draws a still wait as one held picture, with no frames of
   its own to sample. Text first seen at the end of one was added just before it, so it is listed from the wait's
   start.
3. **Two things a sample does not start a listing for.**
   - A text seen at one sample and gone at the next. This leaves out each passing value of a number that an updater
     is changing.
   - A bare part of a formula. `TransformMatchingTex` takes both its formulas apart while it plays, and a sample then
     finds the parts (`x`, `=`) where a viewer sees one formula changing.

   Both are still listed if they are on screen at the end of a play, as before.
4. **The critic prompt says what the times are:** from when the text starts to appear until it is gone, to within
   about half a second, fades included. Its pacing line now points at those times, not at the frame times.

No check is touched, so no defect or warning should change. New tests plant each case
(`evals/tests/fixtures/layout_cases.py`, scene `CaptionTimes`). With the checker before the change that scene lists a
caption that is up for four seconds at one instant, and leaves out a caption that comes and goes inside one play.

## What is run

The 113 renders that critics have been shown or that earlier re-checks used, listed in `jobs.txt`: the 94 of the last
three re-checks and the 19 of the beyond-maths run. All at low quality, from `evals/runs`:

```bash
xargs -P 4 -L 1 sh -c 'mkdir -p "$1" && python ../render_check.py "$0" --out "$1" > "$1/../render.log" 2>&1' < 2027-01-02-text-times/jobs.txt
```

The reference for each render is its committed report from the checker this change starts from: under
`2026-12-30-script-kinds/` for the 94, and the job's own `renders/NN/render/` for the 19.

## Predictions

`compare.py` computes the measures.

| measure | prediction | the fix has failed if |
|---|---|---|
| renders that succeed, and checker errors | 113, and 0 | any render fails that did not, or any checker error |
| defects, warnings, counts and keyframes equal to the reference | 113 of 113 | any differ |
| the seven late captions: listed start against the video | all within 0.5 s | any is still more than 1 s late |
| captions listed more than 1 s late in the 19 beyond-maths renders (`late_starts.py`; its three known false candidates aside) | 0 | any |
| texts of the old list missing from the new one | 0 | any |
| old listings not inside a new one (the text is gone at a sample between two play ends) | under 1% of them; each is read | they are not what the video shows |
| lines added to a render's list (texts not in the old one) | median 0; 5 or fewer in at least 95% of renders | a render's added lines are mostly passing values or formula parts |
| renders whose list passes the critic's 120-line limit and did not before | 0 | any |
| listings whose start moves earlier by more than 1 s | 5 to 25% | not a criterion: it says how often the old list was late |
| total check overhead, against the reference's | under 10% more | more than 25% more |

Every render with more than 10 added lines is read, whatever the totals say.

## What this does not cover

- **The words of a text that is redrawn.** The list reads a text's words from its mobject. After a plain
  `Transform(a, b)` the mobject on screen is still `a`, drawn as `b`, and a text redrawn by `become` or
  `always_redraw` keeps the words it was made with. Such a text is listed under its first words for as long as it is
  on screen. That was so before this change and is so after it: this change is about times. The report counts, from
  the source of the 113 scenes, how many calls do this to a text, so that a fix can be decided on a number.
- **A formula in a matching transform** is listed until the transform starts and again from its end, not during it.
- **Whether critics now judge pacing better.** That needs critiques, and so a model run.
