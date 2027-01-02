# Right times in the critic's text list: results

Planned in [PLAN.md](PLAN.md), which includes an amendment made between the two runs. The measures are in
[compare.txt](compare.txt) (the design that is now in the code) and
[compare_first_design.txt](compare_first_design.txt) (the design it replaced), both written by
[compare.py](compare.py). Each render's report is under `v2set/`, `e2e/`, `harder/` and `beyond/`.

## Result

The fault is fixed. The seven captions that the old list showed 2.3 to 7.6 s late are now listed 0.3 to 0.6 s after
their ink first shows in the video, which is where their fades end. No defect, warning or keyframe changed on any of
the 113 recorded renders, and there was no checker error.

It took two designs. The first listed a text from its first trace to its last, and moved the times of three
quarters of all listings. The second lists a text for the time it is fully shown, as the old list did wherever it was
right. It leaves 86.5% of the old listings where they were, to within 0.4 s, and moves the rest.

One older fault is recorded and not fixed: a text whose words are changed by a plain `Transform` or a redraw stays
listed under its first words.

## Predictions against results

The second design, against the amended table.

| measure | prediction | result | |
|---|---|---|---|
| renders that succeed | the reference's 112 | 112 | met |
| checker errors | 0 | 0 | met |
| defects, warnings, counts and keyframes equal to the reference | 113 of 113 | 113 of 113 | met |
| the seven late captions: listed start after the band is first inked | 0.2 to 1.1 s | 0.34 to 0.60 s | met |
| long texts listed more than 1 s late in the 19 beyond-maths renders | 0 | 0 | met |
| texts of the old list missing from the new one | 0 | 0 | met |
| old listings not inside a new one | under 1% | 5 of 2,394 (0.2%) | met |
| old listings that keep both times to within 0.4 s | at least 65% | 2,070 of 2,394 (86.5%) | met |
| lines added to a render's list | median 0; 5 or fewer in at least 95% of renders | median 0; at most 1; 3 in all | met |
| renders whose list passes the critic's 120-line limit and did not before | 0 | 0 | met |
| listings whose start moves earlier by more than 1 s | 3 to 15% | 78 of 2,389 (3.3%) | met |
| total check overhead, same-session comparison | under 25% more | +8.9% and -6.0% in two rounds; its share of render time up from 23.7% to 25.2% | met |

The first design met every criterion of the first table too. What it failed was a measure that table did not have:
25.1% of old listings kept their times.

## What the run shows

**1. The late captions are right.** The engine video's first scene is the case that cost a revision round. Its
caption "The piston goes up and down. The crankshaft goes round." is on screen from 17.1 s.

| | listed |
|---|---|
| old list | 23.73 to 24.93 s |
| new list | 17.60 to 24.93 s |

The other six moved the same way, by 5.0 to 7.2 s, except one that moved by 1.8 s.

**2. Keeping the old meaning mattered.** The first design was the obvious one: note the text at every sample and
list it from the first that has it to the last. It fixed the seven captions. It also made every caption's listing
longer by its fade at each end, a median of 0.67 s earlier and 0.33 s later, so a caption shown in full for one
second could be listed for two and a half. The critic uses these times to judge whether a caption can be read. The
second design lists a text from the end of its fade or write-on to the start of its fade-out, found from how much
of the text is drawn in at each sample. A caption whose fades are plays of their own is listed exactly as before.

**3. What moved, and why.**

- *Starts, 78 listings by more than a second (3.3%), and 10 of the 1,057 long texts.* Text that comes in inside a
  longer play. By the play's source: a fade in, most often beside a longer motion (22); text written in sequence
  with other text (18); a staggered entrance (5); a play that only moves things, where an updater brings the text
  in (3); and 30 in plays built by a helper function, which this count does not read. Besides the engine's
  captions:
  - the Moon video's phase names, which the old list showed for a single instant each and the new one shows for
    about 3 s;
  - a formula in the backpropagation video, listed for an instant and now for 5.5 s;
  - bar values in a softmax scene that are redrawn every frame, so the scene's opening fade cannot fade them. They
    are on screen at full strength from the first frame, and the list now says so.
- *Ends, 51 listings by more than a second (2.1%), at most 2.7 s.* Text that stays on into a longer play and then
  goes. At least 27 are in a play with a `ReplacementTransform` and 4 in a matching transform; 19 are in plays built
  by a helper function. A text that is morphed into the next keeps its full strength while it changes shape, so it
  is listed until the morph ends. The amendment said so beforehand. Where the morph starts late in its play the new
  end is nearer the truth than the old one, and where it fills the play it is late by the morph.
- *Five old listings are now split in two.* All five are real. A label leaves the frame in the middle of a play and
  comes back (one scene, in three of its versions). Two readouts pass through other values in the middle of a play
  and return.
- *Three lines are new,* one each in three renders: texts on screen for a third of a second inside one play.

**4. Text in 3D scenes is now sampled too.** The seven renders that are a `ThreeDScene` had no samples before. Their
findings are unchanged, since no check runs at those samples.

**5. Cost.** The change adds about 1.5% to a render's time ([timing.txt](timing.txt)). The old and the new checker
ran on the same 19 scenes, one after the other, twice. In seconds the check overhead went up 8.9% in one round and
down 6.0% in the other, because the machine's speed drifted by about 10% between batches. The overhead's share of
render time does not depend on that drift, and rose from 23.6% and 23.9% to 25.4% and 25.0%. The plan's own measure,
against reports from an earlier session, says +50%, and is not usable: the same renders took 38% longer in this
session.

## Deviations

- **The design changed between the two runs,** after the first run's comparison was read. The amendment in PLAN.md
  was committed before the second design ran on any recorded render. Its predictions were written knowing the first
  run's results, and the first run had already shown that the seven captions could be fixed.
- **The first table's first row was wrong.** It predicted 113 successful renders. One of the 113 is a recorded render
  failure and fails the same way now.
- **The second run's reports replaced the first's.** `compare_first_design.txt` is what is kept of the first run.
- **The same-session timing was added.** The plan's overhead measure compares against reports made in an earlier
  session, and the three sessions' render times differ by up to 38% for the same scenes.

## Not covered

- **The words of a redrawn text are still wrong.** The list reads a text's words from its mobject. After a plain
  `Transform(a, b)` the mobject on screen is still `a`, drawn as `b`, and a text redrawn by `become` or
  `always_redraw` keeps the words it was made with.
  - *An example.* In the ranked-choice video's third scene a `Transform` changes Ben's count from 3 to 5 and Cal's
    from 2 to 0. The list shows `3` and `2` for the whole scene and never shows `5`. No critique in that run rested on
    it.
  - *How common.* The 113 scene files hold 71 plain `Transform` calls in 33 files, and by reading them about 22 are
    on a text: a tag, a counter, a readout or a value. Another 56 lines in 16 files redraw something with
    `always_redraw` or `become` and make a text within three lines.
  - *Why it was left.* This change is about times, and no critic issue has yet been traced to the words.
- **A text that is morphed away is listed until the morph ends,** not until it starts (finding 3). Telling a morph
  from a move needs the text's shape as well as its strength, and a wrong guess there could cost more than the
  second or two it would save.
- **A formula in a matching transform** is listed until the transform starts and again from its end, not during it.
- **Whether critics now judge pacing better.** The list is right where it was wrong. What critics do with it needs
  critiques, and so a model run.

## Next steps

1. **Run on the API** when a key is in the environment. This is the step the project is waiting on: cost, latency
   and the configured model's behaviour are still unmeasured.
2. **Fix the words of redrawn text only if a critique is misled by them.** The fix is known in outline: take the
   words from the target when a `Transform` ends, and from the new text on `become`.
