# The pipeline, end to end, on six new prompts (pre-registered)

Written and committed before the pipeline was run on any of these prompts.

## Why

Every earlier run studied one part, on the same five fixed scenes:
- generating a scene with a render-retry loop ([baseline](../2026-12-20-baseline/REPORT.md));
- revising a scene from feedback ([revision](../2026-12-21-revision/REPORT.md),
  [fresh revisers](../2026-12-25-fresh-revisers/REPORT.md));
- checking layout from geometry ([checker v2](../2026-12-26-checker-v2/REPORT.md));
- revising from checker v2's text alone ([text arm](../2026-12-26-text-arm-v2/REPORT.md)), which
  fixed all 13 defects v2 names and caused no regressions.

That settled the architecture. The scene author loops on render_check's text report; one vision
pass follows, for what geometry cannot see.

This run tests the whole system as a product would meet it: a plain question in, a video out,
with no human in the loop. The prompts are ones no earlier run has seen. The questions:
1. Does it finish?
2. Is the result right and good?
3. Does each stage do the job assigned to it?
4. What does a video cost?

## What runs

- **Code:** `pipeline/` at 9f558b1 and `evals/render_check.py` at 5047179, which is unchanged since
  then. This plan changes no code.
- **Command,** from the repository root:

  ```bash
  python -m pipeline batch evals/runs/2026-12-26-e2e-pipeline/prompts.yaml --out evals/runs/2026-12-26-e2e-pipeline/jobs --set audit_final=true
  ```

- **Configuration:** the defaults, except `audit_final=true`.
  - Every role uses `claude-opus-5-6` at effort high, with adaptive thinking.
  - Each author gets 5 renders; there is 1 critic round, which adds 2 renders.
  - The critic sees at most 24 frames.
  - Renders are at 480p15.
  - 3 scene authors run at once.
  - Each job is capped at an estimated $25.
  - `audit_final` adds one more critic pass on each final render. Its verdict is recorded and not
    fed back. It is there to measure, and costs one critic call per revised scene.
- **The six prompts** and their rubrics are in `prompts.yaml`. They cover probability, linear
  algebra, analysis, optimisation, statistics and ML. The rubrics were written with the prompts
  and before any run; the reference values were computed in this commit.
- **Where:** wherever the Claude API can be reached. This cloud session cannot reach it: it has no
  API key, and none can be stored for api.anthropic.com in a cloud environment. The run uses the
  command and commit above whoever runs it. Its job directories are then committed under `jobs/`
  and graded here.

**Deviations** are reported as such:
- any change to `pipeline/` or `render_check.py` before the run ends;
- any change to the configuration;
- any rerun of a job.

A job that dies partway through (an API outage, or a crash) may be resumed with the same command,
which reuses its storyboard and finished scenes. That is reported. A finished job is never rerun
to get a better result.

## Measures

**Automatic.** `summarize.py` computes these from the job files. It is committed with this plan
and was checked on a scripted fake job.

1. **Completion:** each job's status (ok, partial or failed), and each scene's.
2. **The author's loop:**
   - renders per scene;
   - render errors;
   - whether the first render succeeded;
   - v2 findings at the first successful render, at the end of the author's own loop (before the
     critic), and at the final render;
   - `lookup_manim` calls.
3. **The critic:**
   - the share of scenes whose round-1 critique has a blocker or major issue;
   - the number of such issues;
   - the share of those scenes that were revised;
   - serious issues in the audit of the final render.
4. **Plan against result:** video length against the storyboard's planned length; planner calls
   (more than 1 means the first storyboard broke its limits).
5. **Cost and time:**
   - tokens and estimated cost by role;
   - wall time per job;
   - the models that served the calls (a refusal fallback shows up here);
   - calls that had to be sent again.

**Graded.** I grade these from the final video's frames: keyframes, a 1 fps film strip, and crops,
which are committed. The grading is not blind, because there is no other arm to hide it among.

6. **Rubric:** each of the 30 items (5 per prompt) is met (1), partial (0.5) or missed (0), with
   the frame that shows it. Bonus items are noted but not scored.
7. **Content errors:** every number, formula and claim on screen is checked against the
   reference in `prompts.yaml` and against the scene's own values. For momentum and softmax, that
   means recomputing the paths and probabilities from the constants in `scene.py`. Every error is
   listed, with its frame.
8. **Critic validity:**
   - For each round-1 blocker or major issue: is it real, judged from the frame it cites, and was
     it fixed in the final render?
   - Defects I find in the final renders that no critique named: the critic's misses.
9. **Layout score,** 1–5 per video, as in earlier runs.

## Predictions

| measure | prediction | falsified if |
|---|---|---|
| jobs ok, of 6 | 6 | ≤ 4 |
| scenes ok | ≥ 95% | < 85% |
| first render of a scene succeeds | 40–80% | – |
| first successful render has ≥ 1 v2 finding | ≥ 50% of scenes | – |
| 0 v2 findings at the final render | ≥ 90% of scenes | < 75% |
| round-1 critique has a blocker or major issue | 30–70% of scenes | – |
| round-1 blocker/major issues that are real | ≥ 70% | < 50% |
| real round-1 blocker/major issues fixed in the final render | ≥ 70% | < 50% |
| rubric score, of 30 | ≥ 24 (80%) | < 19.5 (65%) |
| content errors, across 6 videos | ≤ 3 | ≥ 7 |
| layout score, median | ≥ 4 | ≤ 3 |
| estimated cost per video | $2–12 | any job stopped by the $25 cap |
| wall time per video | 10–45 min | – |

**Where I expect trouble:**
- `momentum_narrow_valley` and `fourier_square_wave`: the paths and curves must be computed, and
  the critic cannot check numbers to that precision from a 480p frame.
- `bayes_medical_test`: 89.1 false positives invites rounding that changes the ratio.
- Storyboards may plan more text than a silent scene can show at a readable pace. That would show
  up as videos longer than planned and in pacing issues from the critic.
