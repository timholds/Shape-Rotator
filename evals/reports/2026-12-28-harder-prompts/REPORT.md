# The pipeline on six harder prompts: results (stand-in run)

Pre-registered in [PLAN.md](PLAN.md). As in the first run, stand-in agents answered the pipeline's model calls,
because the Claude API cannot be reached from this session. The run was stopped by a usage limit partway and resumed
on the frozen code, as set out in [DEVIATION.md](DEVIATION.md). Grades are in [grading/GRADES.md](grading/GRADES.md),
the automatic measures in [summary.json](summary.json) (the first run's `summarize.py`, with each resumed job's two
call logs joined), the isolation audit in [standin/AUDIT.txt](standin/AUDIT.txt), and each job's files under
`jobs/<id>/`, the final `video.mp4` included.

## Result

All six videos came out, and no number in any of them is wrong. They score 33 of 36 on the rubric, at the top of the
predicted 26–33, with no content errors (3–10 predicted) and a median layout score of 4. The prompts were harder in the
way the rubric measures coverage, not in the way it measures correctness. Every lost point is an idea the storyboard
left out or only half planned. None is a number gone wrong.

The scene authors again had almost nothing to fix. All 24 first renders succeeded, and render_check found one layout
fault in 34 renders. The vision critic did the useful work again: 7 real serious defects, all fixed. It also made 2
serious claims that were false, both of the form "this caption never appears", both because the frames it is shown
fell on either side of the caption.

The run exposed three things to fix:
1. The critic cannot tell "absent" from "not sampled". Its two false serious claims came from that, and one cost a
   revision round.
2. render_check was blind to text cut off at the edge of a 3D scene whose camera frame centre had moved. This was fixed
   after the run (7c3116f), and the fixed checker now reports it on the render where it happened. (Corrected on
   2026-12-30: 7c3116f fixed this only for a centre moved before the first frame. See finding 4.)
3. render_check's tiny-text warning compares nominal font sizes. At the same nominal size, `MathTex` and
   `DecimalNumber` digits come out about two thirds as tall as `Text` (0.68), so small LaTeX labels go unreported.

The fixed ending rule works: no scene ends on an empty frame, against 17 of 24 in the first run.

What this run cannot say: cost, the configured model's own behaviour, and how often the critic misses a wrong number,
since there were none to miss.

## Predictions against results

| measure | prediction | result | |
|---|---|---|---|
| jobs ok, of 6 | 6 | 6 | met |
| scenes ok | ≥ 90% | 24 of 24 | met |
| first render of a scene succeeds | 60–95% | 24 of 24 | above the range |
| 0 v2 findings at the final render | ≥ 85% of scenes | 24 of 24 | met |
| round-1 critique has a blocker or major issue | 30–70% of scenes | 6 of 24 (25%) | below the range |
| round-1 blocker/major issues that are real | ≥ 70% | 7 of 8 | met |
| real round-1 blocker/major issues fixed | ≥ 70% | 7 of 7 | met |
| rubric score, of 36 | 26–33 | 33 (92%) | met, at the top |
| content errors, across 6 videos | 3–10 | 0 | below the range |
| content errors no critique named | ≥ 50% | none to name | untested |
| layout score, median | ≥ 4 | 4 (all six) | met |
| final scenes that end on an empty frame | ≤ 10% | 0 of 24 | met |
| checker errors on the 3D job | 0 | 0 | met |

No falsification criterion was reached. The nearest was the rubric: 34.5 would have meant the set is not harder, and
the run scored 33.

| job | rubric | bonus | renders per scene | round-1 serious (minor) | video (planned) |
|---|---|---|---|---|---|
| svd_unit_circle | 6 | no | 1, 1, 1, 1 | 0 (4) | 158.7 s (159) |
| pendulum_amplitude | 6 | yes | 1, 1, 1, 1 | 0 (5) | 182.5 s (183) |
| gradient_steepest_3d | 5.5 | yes | 1, 3, 2, 3 | 4 (10) | 157.9 s (159) |
| backprop_numbers | 5.5 | yes | 1, 2, 2, 1 | 2 (3) | 203.3 s (207) |
| wagon_wheel_aliasing | 4.5 | yes | 1, 2, 2, 2 | 2 (6) | 171.5 s (172) |
| pagerank_small_web | 5.5 | no | 1, 1, 1, 1 | 0 (5) | 155.7 s (159) |

## What the run shows

**1. The numbers are right by construction, on harder prompts too.** I recomputed every number on screen from the
scene's own constants with `reference.py`:
- the SVD of [[2, 2], [−1, 2]]: σ = 3, 2, the 63.4° and 26.6° turns, and U Σ Vᵀ;
- the pendulum periods: the scenes integrate the full equation by RK4 and take exact periods from the AGM, the same
  function as the reference;
- the gradient of f = 3 − x²/4 − y²/2 at (−1.8, −1.2): (0.9, 1.2), |∇f| = 1.5, and the 1.44 slope along (0.8, 0.6);
- the backprop chain: ŷ = −1, L = 2, ∂L/∂w₁ = −8, and the finite difference 1.9208;
- the wagon wheel's apparent turn per frame for five speeds;
- PageRank's first two rounds as dot counts, the bar heights of rounds 2 to 6, and the settled and damped ranks.

Each place the plan expected trouble came out right:
- the pendulum's motion is integrated, not a sine curve with a longer period;
- PageRank's arrows cross no label and no page;
- the wheel has five spokes, and the scenes explain why the spokes matter;
- backprop's dense diagram agrees with itself.

The mechanism is the same as in the first run. Each planner writes its numbers into the storyboard's `must_be_correct`,
the PageRank planner to the exact fraction for every round, and the authors compute them in code.

What the harder prompts did cost is coverage. The 3 lost points are a learning-rate step (backprop), a sampled-wave
picture and a stated threshold (wagon), a line saying the gradient lives in the input plane, and PageRank's numbers
after round 2. Each goes back to the storyboard, never to an author departing from it. Wagon's planner ruled the
sampled-wave picture out on purpose ("No sampling theory or signal processing assumed"). Planners decide what a video
covers, and the rest of the pipeline delivers it faithfully. Prompts that probe coverage are therefore prompts that
probe the planner.

**2. The author's loop barely ran, again.**
- All 24 first renders succeeded.
- render_check found one layout fault in the 34 renders of the run, on wagon Part4: a sawtooth segment drawn over a
  label. It was real, and the author fixed it before the critic saw the scene.
- The one render error was deliberate: gradient Part4's author added an assertion on its own layout, to print the
  label positions.
- The 3D scene took the most renders, 9 for its 4 scenes, against 4 to 7 for the others.

The open question from the first run is still open: whether scene.md's rules work, or the stand-ins think longer than
the configured model would before rendering.

**3. The critic finds real defects, but reads "not sampled" as "absent".**
- *Round 1.* It raised 8 serious issues in 6 scenes. 7 are real, checked against the frames, and all 7 are fixed in
  the final renders:
  - gradient Part2: captions below the frame, formulas cut off at the left, and a muddy f_x label;
  - gradient Part3: the projection ("shadow") segment hidden under the arrow;
  - backprop Part2: factors not paired with their links;
  - backprop Part3: captions 5 s behind the action;
  - wagon Part3: "80° per frame" shown next to "seen: 0° (frozen)".
- *The false claim.* The eighth issue said wagon Part2's first caption never appears. It is on screen from 3.7 to
  7.3 s. The critic's frames were taken at 3.2 and 7.6 s. The revision it triggered, the scene's only one, was spent
  on nothing.
- *The audit.* Its one serious issue, on the same scene, said beat 3's caption never appears. That caption is on screen
  from 18.7 to 23.2 s, and the audit's frames came at 17.9, 23.5 and 25.6 s. The audit is the last round, so this
  claim only went into the record.

Both false claims are absence claims about text, and absence is exactly what sampled frames cannot establish.
render_check already knows every text mobject on screen at every keyframe. Giving the critic that timeline, and asking
it to check a "never appears" claim against the timeline, would have caught both.

The critic has one more sampling gap, found during this run and fixed after it (e99d57a): it never saw the stretch
after the last keyframe. An 8 s closing sweep in an SVD scene went unreviewed. Minor issues (33 in round 1) do not
start a revision, by design. The ones I checked are real, and some ship: PageRank's emphasis rings cut through
arrowheads, and its captions run ahead of the action.

**4. render_check ran cleanly on 3D but missed what 3D broke.**
- *As predicted.* It raised no checker error on the 3D job's 9 renders, and it skips, by design, the 1 to 4 labels per
  render that live in 3D space.
- *The miss.* It reported nothing on any of them, including gradient Part2's first two renders, whose captions sat
  below the frame and whose formulas ran off the left edge. The author had moved the camera's `frame_center`. Manim
  shifts every mobject drawn by that offset, text fixed in the frame included, but render_check measured against a
  frame centred at the origin. Only the critic caught it.
- *The author's fix.* The author then found the cause by reasoning ("I could not confirm this on frames: the checker
  cannot see the offset"), and the audit confirmed the fix.
- *After the run.* 7c3116f makes the frame follow the camera's centre. Re-run on the first render, the fixed checker
  reports 3 `text_offframe` findings: the formula past the left edge, a caption past the bottom and a formula past the
  top.
- *Corrected on 2026-12-30.* The formula past the top was false, and four later captions below the frame were missed.
  Cairo keeps drawing text fixed in the frame where the first frame put it, so a later `move_camera(frame_center=...)`
  does not move that text, but 7c3116f moved the checker's frame with it. Measured against the frame as drawn, the first
  render has 9 findings: four parts of the formula lines past the left edge, and all five captions past the bottom.
  See `2026-12-30-text-timeline-tex-size/REPORT.md`.

A second blind spot showed up in grading. The `tiny_text` warning compares nominal font sizes with `MIN_FONT_SIZE`
(18), but LaTeX and `Text` at the same size do not render at the same height. PageRank's Part4 bar labels are
`DecimalNumber`s at size 26, whose digits are 11 px tall at 480p. Part3's are `Text` at size 26 and 16 px tall, so the
labels visibly shrink at the join. The pendulum's `Tex` captions show the same effect. Measuring the rendered glyph
height instead would make the warning mean what it says. (Corrected on 2026-12-30: this paragraph and finding 3 first
said 10 px and 60%, from an estimate. Measured: 11.1 px against 16.4 px for a digit at size 26, a ratio of 0.68.)

**5. The ending fix works.** No final scene ends on an empty frame (first run: 17 of 24). Each scene holds its
`hands_off` picture, and the assembler's 0.5 s crossfade into the next scene's redrawn picture does not show.

**6. Plans are kept.** The 24 scenes run 1038.5 s against 1039 s planned, each within −4.3% and +2.9% of its plan.
Every storyboard passed its limits on the first try.

## Cost and time (not measured)

Through the bridge the pipeline made 157 model requests: 6 planner requests, 121 author turns and 30 critic requests.
Each request leaves one `inbox/NN.md`. That count is used because the call logs of the three resumed jobs repeat the
requests that were replayed (DEVIATION.md). The stand-ins' own token totals are again the only proxy for cost: 7.71 M
over 65 completion notices.

| role | tokens |
|---|---|
| authors | 4.20 M |
| critics | 2.73 M |
| planners | 0.78 M |

These include each stand-in's harness and its file reads (897 of them). They are a lower bound, since the stop lost
one reviewer's notice, so they cannot be compared with API usage. Wall time is not reported: three of the six jobs ran
in two parts, hours apart.

## Deviations and incidents

- **Stand-ins answered the model calls,** with the first run's method and messages
  ([../2026-12-26-e2e-pipeline/DEVIATION.md](../2026-12-26-e2e-pipeline/DEVIATION.md)).
- **Usage-limit stop and resume.** See DEVIATION.md. At about 06:00 UTC on 2026-12-28 the account's usage limit
  stopped three jobs mid-scene: gradient, backprop and wagon.
  - *How they were resumed.* About 40 hours later, at 22:35 UTC on 2026-12-29, with the pipeline's own resume, on a
    worktree of the frozen commit d979050. The bridge replayed every reply the stand-ins had already given, after checking that each recorded request
    matched the new one. All 23 replays matched.
  - *One relaxation.* Images were allowed to differ by up to the critic's own "changed" threshold, because re-encoding
    the video changes a frame by a few levels.
  - *Who was affected.* Five stand-ins cut off mid-turn each got one fixed message saying where to pick up.
  - *What it changed.* No reply was rerun, and no job was rerun for a better result.
- **Post-run fixes.** 7c3116f (the checker's frame centre) and e99d57a (the critic's trailing stretch) were committed
  during the stop. The resumed jobs ran on d979050 without them, so no result above depends on them.
- **Isolation audit.** `audit_isolation.py` checked all 60 stand-in transcripts and 1,170 tool calls against the rules
  in PROMPTS.md. It also confirmed that each of the 60 channels had its own stand-in. It found 9 breaches, all on the
  stand-in's own files:
  - copying its own v1 to start v2 (3);
  - `sed` or `grep` to read or edit its own scene (3);
  - listing its own inbox or work folder (2);
  - a stray `tool render /dev/null` (1).

  None gave access to anything the stand-in had not already been given.
- **Grading** is not blind, as PLAN.md says, and the grader relayed every message.
  - *What was graded.* Keyframe sheets, 1 fps strips and the scene code. An error that exists only in motion between
    sampled frames could be missed.
  - *Extra checks.* Every claim above about a critic issue being real, false or fixed was checked on frames pulled from
    the videos at the critic's own timestamps.

## What this evidence does not support

- **Production quality.** As in the first run, the configured model, its effort and its cost were not exercised.
  First-render success may depend on how long the author thinks.
- **Critic recall on content.** With no wrong numbers in the run, nothing here measures whether the critic would catch
  one. The prediction that it would miss most of them stands untested.
- **"Harder" in general.** These six are harder than the first run's in structure: 3D, dense diagrams, iteration,
  integration. They are still textbook topics with crisp numbers, and the rubric is near its ceiling again.

## Next steps, in order

1. **Make the critic's absence claims checkable.** Pass it the text timeline render_check already records, and tell it
   to check a "never appears" claim against that list. This run's two false claims are the test cases.
2. **Make `tiny_text` measure rendered height,** not nominal font size, so LaTeX labels count. Re-check it on the
   checker-v2 set, as with every threshold change.
3. **Run on the API** from a machine with a key, using the commit and command in PLAN.md. That measures cost, wall
   time and the configured model.
4. **Make the next prompt set probe the planner.** Coverage is now where points are lost. Use constraints set by the
   user (an audience, a length, numbers to use, an idea to include) and less canonical topics.
