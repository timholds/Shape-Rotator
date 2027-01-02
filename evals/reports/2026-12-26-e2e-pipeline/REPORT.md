# End-to-end pipeline on six new prompts: results (stand-in run)

Pre-registered in [PLAN.md](PLAN.md). The run deviates from it as set out in [DEVIATION.md](DEVIATION.md): the
pipeline ran unchanged, but stand-in agents answered its model calls, because the Claude API cannot be reached from
this session. Grades are in [grading/GRADES.md](grading/GRADES.md), the automatic measures in
[summary.json](summary.json), the isolation audit in [standin/AUDIT.txt](standin/AUDIT.txt), and each job's files under
`jobs/<id>/`, the final `video.mp4` included.

## Result

All six videos came out, and all six are correct: 30 of 30 rubric items, no content errors, median layout 4. Writing
the videos was the easy part. Nearly every scene rendered on the first try with no layout findings, so the author's
render-and-check loop had almost nothing to do. The vision critic did the useful work: it found all five serious
defects in the run, all real and all fixed. Three of them were collisions the layout checker should have reported and
didn't.

The run exposed three faults to fix before an API run:
1. The prompts disagree about how a scene should end. As a result, 17 of the 24 final scenes fade to an empty frame, and one more fades out everything but a
   trail of dots.
2. render_check v2 cannot see two short labels running into each other side by side.
3. render_check v2 crashes when a scene keeps a ValueTracker on screen.

What this run cannot say: cost, the configured model's own behaviour, and how the pipeline does off textbook topics.
The rubric has hit its ceiling on these prompts.

## Predictions against results

| measure | prediction | result | |
|---|---|---|---|
| jobs ok, of 6 | 6 | 6 | met |
| scenes ok | ≥ 95% | 24 of 24 | met |
| first render of a scene succeeds | 40–80% | 24 of 24 | above the range |
| first successful render has ≥ 1 v2 finding | ≥ 50% of scenes | 1 of 24 (4%) | missed, far fewer |
| 0 v2 findings at the final render | ≥ 90% of scenes | 23 of 24 | met |
| round-1 critique has a blocker or major issue | 30–70% of scenes | 5 of 24 (21%) | below the range |
| round-1 blocker/major issues that are real | ≥ 70% | 5 of 5 | met |
| real round-1 blocker/major issues fixed | ≥ 70% | 5 of 5 | met |
| rubric score, of 30 | ≥ 24 | 30 | met, at the ceiling |
| content errors, across 6 videos | ≤ 3 | 0 | met |
| layout score, median | ≥ 4 | 4 (all six) | met |
| estimated cost per video | $2–12 | not measured | untested (DEVIATION.md 5) |
| wall time per video | 10–45 min | 22–56 min | untested (DEVIATION.md 5) |

No falsification criterion was reached.

| job | rubric | bonus | renders per scene | round-1 serious (minor) | video (planned) | wall |
|---|---|---|---|---|---|---|
| bayes_medical_test | 5 | yes | 1, 1, 1, 3 | 1 (4) | 163.5 s (163) | 31.2 min |
| determinant_area | 5 | no | 1, 1, 2, 1 | 1 (7) | 165.4 s (165) | 24.2 min |
| fourier_square_wave | 5 | yes | 2, 1, 1, 1 | 1 (5) | 150.7 s (146) | 22.2 min |
| dice_bell_curve | 5 | yes | 1, 1, 1, 1 | 0 (6) | 155.6 s (154) | 39.1 min |
| momentum_narrow_valley | 5 | yes | 2, 1, 2, 2 | 2 (11) | 165.6 s (167) | 56.2 min |
| softmax_temperature | 5 | yes | 1, 2, 1, 1 | 0 (4) | 161.5 s (161) | 49.0 min |

## What the run shows

**1. Content is right, and right by construction.** I recomputed every number on screen from the scene's own
constants:
- the momentum paths: GD at step 20 is 1.04 from the minimum, momentum 0.09, and GD first gets that close at step 51;
- the softmax probabilities at T = 0.1, 0.5, 1, 2 and 10, and the five sampled words;
- the Fourier peak heights;
- the Bayes counts: 90 of 981, 9.2%;
- the dice counts: 27 of 216, and 4,395,456 of 60,466,176;
- the determinant examples.

All of them are right. In the momentum and Fourier scenes, where I expected trouble, the authors computed the values in
code and asserted them against the arrays they plotted. The Bayes planner sidestepped the 89.1-person rounding by
using 10,000 people. Five of the six videos also cover their bonus item. The miss is determinant, which never mentions
the inverse.

**2. The author's loop barely ran.** I predicted that 40–80% of first renders would succeed and that at least half of
the successful ones would have layout findings. In fact all 24 succeeded and only 1 had findings. Eight scenes took a
second render:
- five because the critic asked;
- bayes Part4, because render_check crashed on it (item 4);
- momentum Part1, for its two findings, one of which the author kept on purpose;
- softmax Part2, at its author's own choice.

Authors looked up the Manim docs 44 times in 24 scenes. The run cannot say why first renders went so much better than
in the earlier experiments. Three explanations are open, and only an API run, with its token counts, can tell them
apart:
- scene.md's layout rules work;
- the stand-ins think longer before their first render than the configured model would;
- the checker misses more than its validation suggested (item 4 is one such miss).

**3. The critic is where the quality came from.**
- *Serious issues.* Five were raised in round 1, all real and all fixed. The audits of the five revised renders found
  nothing serious.
- *What it caught.* Two of the five were text collisions in momentum and one was an indicated tile that never appears
  in determinant. It also caught the touching boxes in bayes Part1, rated minor.
- *What it missed.* Nothing that changes meaning. Its main miss is momentum Part4's schematic bars. They imply
  momentum needs a fifth of the steps, while the untuned race the viewer has just watched took 20 against 51. It
  also missed the orange trail dots that momentum Part3's fade-out leaves on its last frame; the round-1 critique
  called that frame empty.
- *Minor issues.* It raised 37 in round 1, and none that I checked is false. Minor issues do not start a revision, by
  design, so most of them are in the final videos: small exponents and fractions, ragged label heights, the bayes
  boxes.

The critic did work out of its validated range: per the plan, it found five issues in 24 scenes, below the predicted
30–70%. With n = 5, the 100% precision and fix rate are encouraging, not established.

**4. render_check v2 has a blind spot and a crash.**
- *Blind spot.* Two single-line labels side by side can run into each other unreported. For text at font size 26 or
  below, the line is under 0.30 units tall. That is less than `MIN_SHARED_EDGE`, so `text_gap` skips the pair. Only
  `text_overlap` is left, and it needs 10% of the smaller box. The momentum collisions overlapped by 9.9% and 3.1%.
  GRADES.md gives the geometry, recomputed with the checker's own box function.
- *Crash.* `_is_visible` uses `hasattr(m, "get_fill_opacity")` as its guard. Manim's `__getattr__` makes that true
  for a ValueTracker, which has no fill. This raised 5 checker errors on 1 of the run's 32 renders (bayes Part4, render
  1). The render itself was fine, and the author rendered again.

Both are bugs in the frozen checker and will be fixed after the run. Any change to the thresholds needs re-validating
on the checker-v2 set.

**5. The prompts disagree about how a scene ends.** scene.md tells authors to fade out unless `hands_off` continues
the picture. Planners write `hands_off` as "Ends on …", which authors read as allowing the fade.
- *First renders.* 22 of 24 fade out at the end: 21 to an empty frame, and momentum Part3 to a stray trail of
  orange dots that its fade-out missed.
- *How the critic rated it.* The same defect got a different verdict each time: major twice, minor 13 times and not
  mentioned 7 times. Since only major issues start a revision, whether it was fixed depended on the critic's rating.
- *Final scenes.* 4 scenes were changed to hold their picture, which leaves 17 of 24 ending on an empty frame, plus
  momentum Part3's stray dots. Each video therefore passes through black between scenes.

I did not grade the fade as a fault, because the authors followed their instructions. It is a fault in the
instructions, and the fix belongs there: one rule, either hold the last frame and let the assembler add transitions,
or always fade. Leaving it to the critic does not work.

**6. Plans are kept.** The six videos total 962 s against 956 s planned. The largest overrun is 6% (fourier Part2), and
every planner's first storyboard passed its limits. I had worried that storyboards would ask for more text than a
silent video can show. That did not happen.

## Cost and time (not measured)

The pipeline logged 140 calls, all at zero tokens under the name `standin`. As DEVIATION.md set out, cost is not
measured. The only proxy is the stand-ins' own token totals: 6.67 M over 64 agent turns, split as below.

| role | tokens |
|---|---|
| authors | 3.28 M |
| critics | 2.65 M |
| planners | 0.74 M |

Per job that is 0.86–1.39 M. These totals include each stand-in's own harness and its file reads (830 of them), so
they cannot be compared with API usage.

Wall time ran from 22 to 56 minutes. That figure includes stand-in latency and three jobs sharing 4 CPUs. The jobs
running at 02:23 UTC (dice, momentum and softmax) also lost time to the usage-limit stop described below. The
momentum and softmax planners took 39 and 31 minutes, against 6 to 9 minutes for the other four. Allowing for the
stop, every job falls within 10–45 minutes. Even so, the prediction was not tested.

## Deviations and incidents

- **Stand-ins answered the model calls.** See DEVIATION.md. The results measure the pipeline with a capable model of
  the same family running in its own harness, not with the configured model at its configured effort.
- **Usage-limit stop.** From about 02:23 to 02:40 UTC, the account's usage limit stopped five stand-ins mid-turn:
  - the momentum and softmax planners;
  - the dice Part4 author;
  - the dice reviewers for Part1 and Part2.

  At 02:47 each got the one fixed reminder that DEVIATION.md allows. All five then replied. No call failed, and nothing
  was rerun. For these five, the token totals cover only the resumed part.
- **Isolation audit.** `standin/audit_isolation.py` checked all 59 stand-in transcripts, 1,082 tool calls in all
  (end-of-turn reports not counted), against the rules in PROMPTS.md. It also confirmed that each of the 59 channels had
  its own stand-in. It found 4 breaches, all self-reported and all on the stand-in's own work file:
  - `cp scene_v1.py scene_v2.py` by bayes Part4, momentum Part1 and momentum Part3;
  - a `sed` on its own scene by softmax Part2.

  None gave access to anything the stand-in was not already given. The pattern is natural: starting v2 from a copy of
  v1 is the obvious shortcut, and the rules forbid it only because they allow `tool` and `answer` and nothing else.
- **Grading.** It is not blind, as PLAN.md says. The grader is also the orchestrator, who relayed every message and so
  saw the critiques before grading.
- **The checker crash** on bayes Part4, render 1 (item 4). It happened in the frozen checker, so it is reported, not
  fixed, during the run.

## What this evidence does not support

- **Production quality.** The configured model, its effort setting and its cost were not exercised, and neither was
  the API path in `llm.py` (DEVIATION.md 1, 4 and 5). First-render success in particular may depend on how long the
  author thinks.
- **Generality.** The six prompts are textbook topics with crisp numbers, and a strong model writes their rubric items
  by default. A perfect 30 of 30 cannot tell good pipelines from great ones. The next prompt set needs topics that are
  less canonical, constraints set by the user, a 3D scene, and longer videos.
- **Critic calibration.** Five serious issues are too few to estimate its precision or recall. The fade shows its
  severity ratings vary for the same defect.

## Next steps, in order

1. Fix the end-of-scene rule in scene.md and the planner prompt. Then add a check that a scene's last frame matches
   its `hands_off`.
2. Fix render_check:
   - catch side-by-side text collisions, for example by reporting any real intersection of two text boxes as
     `text_gap` whatever their shared edge;
   - fix the ValueTracker crash.

   Add tests for both, and re-run the checker-v2 validation to measure false positives.
3. Run the same six prompts on the API from a machine with a key, using the commit and command in PLAN.md. That
   measures cost and wall time, and whether the configured model matches the stand-ins.
4. Write a harder prompt set to get off the rubric's ceiling.

## After the run

- **Checker crash fixed** (db72b7a). render_check now skips ValueTrackers when it decides visibility and centres, and a
  fixture covers the case. Bayes Part4 render 1 now checks with no errors and no findings.
- **Ending rule fixed** in the commit that adds this section.
  - *The rule.* Every scene ends holding its `hands_off` picture and never fades out (scene.md, the planner prompt and
    the storyboard schema). The critic prompt treats a fade-out at the end as major.
  - *The assembler.* It joins scenes with a 0.5 s crossfade (`crossfade_s`). Into a scene that starts empty, that reads
    as a fade to black; into one that redraws the same picture, it cannot be seen.
  - *The render tool.* It now tells the author when the last frame is empty (brightest pixel below 24 of 255). On this
    run's 32 renders the check agrees with the frames: 21 of the 24 first renders end empty.
- **Correction.** The first version of this report counted 22 first renders and 18 final scenes ending on black. Those
  counts came from mean brightness. Momentum Part3's last frame keeps a trail of orange dots that its fade-out missed,
  so the counts are 21 and 17, plus that scene. No critique noticed the dots, and it is now listed among the critic's
  misses.
- **Blind spot narrowed** (`../2026-12-28-text-gap/REPORT.md`). `text_gap` now catches two text boxes that intersect
  when they face along half their shorter facing edge, so small labels side by side count. Both momentum collisions
  are now reported. Re-checked on the checker-v2 set and this run's renders, it adds no other findings and loses none.
  The pre-registered first version also flagged parts of one formula and was falsified (precision 0.29). Labels
  0–0.05 apart without touching are still missed.
