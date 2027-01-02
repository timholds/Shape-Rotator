# The pipeline on four prompts outside mathematics: results (stand-in run)

Pre-registered in [PLAN.md](PLAN.md). As in the two earlier runs, stand-in agents answered the pipeline's model calls,
because the Claude API cannot be reached from this session. The code is the commit that adds the plan (bd3faec),
unchanged through the run. Grades are in [grading/GRADES.md](grading/GRADES.md), the automatic measures in
[summary.json](summary.json) (the first run's `summarize.py`) and [measure.json](measure.json) (this run's
`measure.py`), the isolation audit in [standin/AUDIT.txt](standin/AUDIT.txt), and each job's files under
`jobs/<id>/`, the final `video.mp4` included.

## Result

All four videos came out, and each scores 6 of 6 on its rubric: 24 of 24, above the predicted 19 to 22. No fact,
number or picture in them is wrong (2 to 7 errors predicted). None of the failures I expected happened. The Moon's
lit side and the order of its phases are right in every view. The engine's rod keeps its length, and its valves and
spark are timed right. Sodium goes in before potassium goes out. The nine-ballot election counts correctly round by
round, and the first-round leader loses.

The plan said beforehand what a score of 23 or 24 would mean: this rubric did not find the pipeline's limits outside
mathematics either. That is the result. It is the third rubric in a row at or near its ceiling (30 of 30, 33 of 36,
24 of 24), each written and graded by me, not blind.

The run did find one fault, in something an earlier fix added. The list of on-screen text that the critic is given
shows a caption's start late when the caption fades in during a long animation. In the engine video seven captions
are listed 2.3 to 7.6 s late. The critic's one serious issue on that video rested on those times and was false. It
cost a revision round that changed nothing a viewer would notice.

## Predictions against results

| measure | prediction | result | |
|---|---|---|---|
| jobs ok, of 4 | 4 | 4 | met |
| scenes ok | ≥ 90% | 16 of 16 | met |
| first render of a scene succeeds | 70–100% | 16 of 16 | met |
| no layout defect at the final render | ≥ 80% of scenes | 14 of 16 (88%) | met |
| round-1 critique has a blocker or major issue | 30–70% of scenes | 2 of 16 (13%) | below the range |
| round-1 blocker or major issues that are real | ≥ 70% | 1 of 2 | below; not falsified (< 50%) |
| real round-1 blocker or major issues fixed | ≥ 70% | 1 of 1 | met |
| rubric score, of 24 | 19–22 | 24 | above the range |
| every prompt scores at least 4 of 6 | yes | 6, 6, 6, 6 | met |
| content errors, across 4 videos | 2–7 | 0 | below the range |
| content errors no critique named | ≥ 50% of them | none to name | untested |
| blocker or major claims of absence that are false | 0 | 1 | not met; not falsified (≥ 2) |
| layout score, median | ≥ 4 | 4 (all four) | met |
| final scenes that end on an empty frame | ≤ 10% | 0 of 16 | met |
| checker errors | 0 | 0 | met |
| final renders with a tiny_text warning | ≤ 40% of scenes | 0 of 16 | met |

No falsification criterion was reached. Three predictions missed on the good side (rubric, content errors, serious
issues per scene). Two missed on the bad side, both through the same critique: the false serious issue on the engine
video.

| job | rubric | bonus | renders per scene | round-1 serious (minor) | video (planned) |
|---|---|---|---|---|---|
| moon_phases | 6 | yes | 2, 1, 1, 1 | 1 (5) | 164.9 s (169) |
| action_potential | 6 | no | 1, 2, 1, 1 | 0 (4) | 166.8 s (169) |
| ranked_choice_count | 6 | no | 1, 1, 1, 1 | 0 (2) | 138.9 s (146) |
| four_stroke_engine | 6 | yes | 2, 1, 1, 1 | 1 (3) | 160.7 s (168) |

## What the run shows

**1. The pipeline carries over to a mechanism, a procedure, a spatial picture and a moving linkage.** The four
prompts were chosen for ways a picture can be wrong without a wrong number in it. None of those happened. The reason
is visible in the plans and the code. Each planner wrote the shared facts into the storyboard once: the election
("THE ELECTION (identical in every scene): 9 ballots. 4 ballots rank A, B, C (1st, 2nd, 3rd). 3 ballots rank B, C, A.
2 ballots rank C, B, A."), the engine's crank radius and rod length, the voltage trace's keypoints in milliseconds and millivolts. Each
author then computed its picture from them. Four authors who never saw each other's code drew the same engine with
the same rod, because all four placed the piston by the same formula. The ranked-choice scenes assert their own
counts (`assert sum(tally.values()) == N_BALLOTS`).

**2. The rubric is at its ceiling, so stand-in runs have nothing more to say about quality.** Every item scored 1.
The weakest is the neuron's voltage trace, whose time axis has no label and whose scale comes only from a "≈ 2 ms"
bracket. The nearest thing to a content error is in the same video: its dots show 4 of 14 sodium ions entering in one
spike, where a real spike moves a very small share, and no caption says so. I did not count it, and a stricter grader
would. Neither changes the conclusion. A fourth run of this kind would score the same way.

**3. The critic's text list has wrong start times.** `render_check` notes the text on screen at the end of each
play, and the critic prompt tells the critic it may judge from those times that a caption is "on screen too briefly
to read or at the wrong moment". A caption that fades in at the start of a long play is listed from that play's end.

- *How often.* 7 of the 104 long-text listings in the 18 renders the critics saw, by 2.3 to 7.6 s, all in the engine
  video and in all four of its scenes ([grading/late_captions.jpg](grading/late_captions.jpg)). Its authors fade a
  caption in inside the play that turns the crank. The other three videos give each caption a play of its own, and
  their times are right to within a fade.
- *What it cost.* The engine's first scene has a caption on screen from 17.1 s to 25.2 s, through both turns of the
  crank. The list has it from 23.7 s to 24.9 s. The critic had no frame in between and reported a major issue: the
  caption is up for "about 1.2 s", after the motion is over. The author moved the fade-in half a second earlier, a
  second render was made, and an audit passed it.
- *What it means for the earlier fix.* The list was added after the harder run to stop false claims that a caption
  never appears, and no critique here makes one. It is right about whether a text appears. It is not right about
  when.

**4. The critic found little, and one of its two serious issues was real.** The real one is the kind only a viewer
of frames could find: in the Moon video's first scene, Earth's shadow band stopped 36 px short of the "Seen from
Earth" crescent with the crescent's dark side facing it, so the picture showed the very belief the scene sets out to
refute. The author shortened the band and the audit passed it ([grading/serious_issues.jpg](grading/serious_issues.jpg)).
Of the 14 minor issues, 9 are about pacing: a caption up too briefly, or motion that starts as its caption appears.
With no content errors in the run, nothing here measures whether the critic would catch one.

**5. Authors used judgement about the checker's reports.** Two ranked-choice scenes end with one finding each: a
line drawn over the name "Cal". It is the strike-through the plan asks for. Both authors said so and left it, and
both critics agreed. The one small-text warning in the run (the neuron's channel labels) was acted on: the author
enlarged the labels and moved a channel to make room, and the next render is clean.

**6. The small-text prediction is met and says little.** No final render carries the warning, against 62% of the
earlier runs' final renders under the same checker. Three of these four videos set nearly all their text with
`Text`, which the warning rarely touches. The neuron video sets every caption in TeX with superscripts, and its one
warning was acted on. That is one case in favour of the warning as it is now worded, no more.

**7. Plans are kept.** Every scene runs between 0 and 5.7% short of its planned length. Every storyboard passed its
limits on the first try. All 19 renders succeeded.

## Cost and time (not measured)

Through the bridge the pipeline made 91 model requests: 4 planner requests, 69 author turns and 18 critic requests.
The scenes used 19 renders and 32 documentation lookups. The stand-ins' own token totals are again the only proxy for
cost: 4.17 M over 38 stand-ins, each counted once at its last notice.

| role | stand-ins | tokens |
|---|---|---|
| authors | 16 | 1.93 M |
| critics | 18 | 1.75 M |
| planners | 4 | 0.50 M |

These include each stand-in's harness and its file reads, so they cannot be compared with API usage. A video took 16
to 36 minutes with two jobs running at a time. That is the stand-ins' latency, not the API's.

## Deviations and incidents

- **Stand-ins answered the model calls,** with the first run's method and messages
  ([../2026-12-26-e2e-pipeline/DEVIATION.md](../2026-12-26-e2e-pipeline/DEVIATION.md)). No job was rerun or resumed,
  and nothing under `pipeline/` or in `render_check.py` changed during the run.
- **One stand-in broke a rule.** The author of the neuron video's second scene ran one `cp` of its own scene file
  inside its own folder, where only the tool command is allowed, and said so in its hand-back. The audit shows that
  one breach in 711 tool calls by 38 stand-ins. No stand-in read anything outside its folder.
- **`measure.py` read the wrong field** of the checker's warning records (`message`; the checker writes `detail`).
  It failed on the first scene with a warning and was corrected before any total was computed.
- **Grading** is not blind, and the grader relayed every message.
  - *What was graded.* Keyframe sheets, 1 fps strips, the text each checker report lists, and the scene code. An
    error that exists only in motion between sampled frames could be missed.
  - *A wrong first reading.* I first judged the engine's major issue true, because the text list agreed with it. The
    frames pulled at the critic's own times showed the caption on screen. The other claims about critic issues in
    GRADES.md were then checked against the videos and not against the list.

## What this evidence does not support

- **Production quality.** As in both earlier runs, the configured model, its effort, its cost and its latency were
  not exercised.
- **Critic recall on content.** There was again no content error for the critic to catch.
- **"Outside mathematics" in general.** These are four textbook topics with settled facts and a known picture. A
  topic with contested facts, no standard picture, or a user's own constraints is untested.
- **The grades as a measure of what a viewer learns.** I wrote the rubrics and graded them, and nobody has watched
  these videos to learn from them.

## Next steps, in order

1. **Make the text list's times right.** `render_check` already samples each play as it runs; note the text at those
   samples as well as at the end, so a caption's listed start is when it appears. The seven captions above are the
   test cases. This is a fault in what the critic is told, with a known cause, and it has now cost a revision round.
2. **Run on the API** when a key is in the environment, with the commit and command in PLAN.md. Cost, latency and the
   configured model's own behaviour are the open questions for the product, and no stand-in run can answer them.
3. **Stop measuring quality with this kind of rubric.** If another quality run is wanted, change what it can find:
   prompts with a user's own constraints (an audience, a length, numbers to use), a grader who did not write the
   rubric, or viewers.

Left alone on purpose: the checker reports an intended strike-through as a line over text. Authors and critics
handled it, and an exemption would be one more checker rule.
