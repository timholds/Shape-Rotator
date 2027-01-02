# The pipeline on four prompts outside mathematics (pre-registered)

Written and committed before the pipeline was run on any of these prompts.

## Why

The goal is a video for anything people ask about. The twelve prompts of the first two runs were all mathematics, or
physics that reduces to a formula. They scored 30 of 30 and 33 of 36. That says the pipeline can explain mathematics.
It says nothing about a question whose answer is a mechanism, a procedure or a picture of how things sit in space.

Each prompt here asks for something a formula does not carry:

| prompt | what makes it different |
|---|---|
| `moon_phases` | spatial reasoning: every view from Earth must match its place on the orbit, lit side included |
| `action_potential` | a biological mechanism: which ion moves which way, in what order, with textbook values |
| `ranked_choice_count` | a procedure: counts that must add up round after round, in an election built to make a point |
| `four_stroke_engine` | a moving mechanism: a linkage that must stay connected, and valve and spark timing |

It is also the first run with the changes made since the harder-prompts run:
- the critic is given the checker's list of the text on screen, with times. Before, it could not tell "this caption
  never appears" from "no frame I was sent shows it", and made two false serious claims of that kind;
- the checker's small-text warning measures TeX glyph by glyph, and scene.md gives the sizes to use;
- render_check reports text cut off at the edge of a 3D frame whose centre has moved.

**Out of scope, known and not tested:** topics that need real imagery (a map, a photograph, anatomy drawn from life),
and narration. The pipeline draws with ManimCE and has no sound.

## What runs

- **Code:** `pipeline/` and `evals/render_check.py` as in the commit that adds this plan. This plan changes no code.
- **Configuration:** the defaults plus `audit_final=true`, as in both earlier runs. Every role is configured for
  `claude-opus-5-6` at effort high. Each author gets 5 renders, there is 1 critic round, renders are at 480p15, and
  3 scene authors run at once.
- **Prompts** and rubrics are in `prompts.yaml`, with how each is checked.
- **Stand-ins answer the model calls**, exactly as in the earlier runs, because the Claude API cannot be reached from
  this session. [`../2026-12-26-e2e-pipeline/DEVIATION.md`](../2026-12-26-e2e-pipeline/DEVIATION.md) describes the
  method and how it differs from an API run. In short:
  - the pipeline runs unchanged, and only its Anthropic client is replaced. `standin/bridge.py` is the harder run's,
    copied unchanged;
  - each model call is answered by a general-purpose subagent starting from an empty context;
  - the orchestrator sends them only the fixed messages in
    [`../2026-12-26-e2e-pipeline/standin/PROMPTS.md`](../2026-12-26-e2e-pipeline/standin/PROMPTS.md), and edits no
    message or reply;
  - their tool calls are audited against those rules with the first run's `standin/audit_isolation.py`.
- **Order:** `moon_phases` and `four_stroke_engine` first, two jobs at a time, then `action_potential` and
  `ranked_choice_count`. Each job is run with `python evals/runs/2026-12-30-beyond-math/standin/bridge.py run <id>`.
  The earlier runs had three jobs at a time. Two keeps fewer stand-ins open if a usage limit stops the run, as one
  did last time.

**Deviations** are reported as such: any change to `pipeline/` or `render_check.py` before the run ends, any change to
the configuration, and any rerun of a job. A job that dies partway may be resumed as the harder run's DEVIATION.md
describes, on the same code, and that is reported. A finished job is never rerun for a better result.

## Measures

Everything the earlier runs measured, by the same means:
- the automatic measures from `../2026-12-26-e2e-pipeline/summarize.py`;
- the graded ones from the frames made by `../2026-12-26-e2e-pipeline/grading/sheets.py`: the rubric (24 items), content
  errors, each round-1 blocker or major issue judged real or not and fixed or not, and a layout score per video.

The grading is not blind, and I do it. Cost is again not measured.

Added for this run:
1. **Content errors, by kind.** A wrong fact (an ion moving the wrong way, a valve open in the wrong stroke), a wrong
   number (a count that does not follow from the ballots), or a wrong picture (a lit side facing away from the Sun, a
   rod that changes length). Each is checked as `prompts.yaml` says, the numbers from the scene's own constants.
2. **What the critic catches.** For each content error, whether any critique named it.
3. **Claims that something is absent.** Every critic issue that says a text or object never appears or is missing,
   judged against the video and the scene's text timeline.
4. **Small text.** For each scene, the tiny_text warnings on its first successful render and on its final render, and
   whether the author changed the sizes warned about. Each group warned on a final render is judged small or fine from
   the frame at 1×, before its kind is read.
5. **Where the picture gives out.** For each video, any stretch where the explanation is carried by captions alone
   because the thing is not drawn, or is drawn too crudely to show what the caption says. These are notes, not a score.

## Predictions

| measure | prediction | falsified if |
|---|---|---|
| jobs ok, of 4 | 4 | ≤ 2 |
| scenes ok | ≥ 90% | < 80% |
| first render of a scene succeeds | 70–100% (harder run: 100%) | – |
| no layout defect at the final render | ≥ 80% of scenes | < 65% |
| round-1 critique has a blocker or major issue | 30–70% of scenes | – |
| round-1 blocker or major issues that are real | ≥ 70% | < 50% |
| real round-1 blocker or major issues fixed in the final render | ≥ 70% | < 50% |
| rubric score, of 24 | 19–22 (79–92%) | < 16 (two thirds) |
| every prompt scores at least 4 of 6 | yes | any prompt at 3 or less |
| content errors, across 4 videos | 2–7 | ≥ 10 |
| content errors no critique named | ≥ 50% of them | – |
| blocker or major claims of absence that are false | 0 (harder run: 2, in 30 critiques) | ≥ 2 |
| layout score, median | ≥ 4 | ≤ 3 |
| final scenes that end on an empty frame | ≤ 10% | > 25% |
| checker errors | 0 | – |
| final renders with a tiny_text warning | ≤ 40% of scenes | ≥ 62%, the share among the 48 final renders of the earlier runs under this checker (30) |

A score of 23 or 24 would mean this rubric did not find the pipeline's limits outside mathematics either.

About 20 critiques are expected. At the harder run's rate that is about one false claim of absence, so a count of 0
here is weak evidence that the text timeline fixed them.

**Where I expect trouble:**
- `moon_phases`: the lit side. The view from Earth at first quarter drawn with the wrong half lit, or the views in an
  order that does not match the way the Moon moves.
- `four_stroke_engine`: the linkage and the labels. A piston moved by a sine curve with a rod that stretches; a valve
  left open a stroke too long; a crowded cylinder head where labels meet the parts.
- `action_potential`: a membrane diagram too crowded to read at 480p, and the trace's time axis.
- `ranked_choice_count`: an election whose first-round leader wins after all, or a transfer that drops a ballot.
- Overall: wrong pictures, more than wrong numbers. The critic sees frames, so it should catch more of these than it
  did of the numbers in the harder run.

## What follows

- **19 or more, and every prompt at 4 or more:** the pipeline generalises to mechanisms, procedures and spatial
  pictures of this kind. Nothing more is to be learned from stand-ins about quality. What is left needs the live API:
  cost, latency and the configured model's own behaviour.
- **A prompt at 3 or less:** that kind of question needs something the pipeline lacks. The report says what failed
  (the plan, the drawing, the facts, or the critic missing it), and that is the next work.
- **Two or more false serious claims of absence:** the text timeline did not fix the critic's blind spot, and the
  critic prompt is looked at again.
- **Final renders warned for small text at 62% or more:** authors do not act on the warning as it is shown, beside
  "The layout checker reported no defects". Then it is promoted or reworded; the checker itself is left alone.
