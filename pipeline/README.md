# pipeline: a question in, an explainer video out

```
question ─▶ planner ─▶ storyboard ─┬─▶ scene author 1 ─┐
                                   ├─▶ scene author 2 ─┼─▶ assembler ─▶ video.mp4
                                   └─▶ scene author N ─┘
scene author:  write scene.py ─▶ render_scene (ManimCE + render_check v2) ─▶ revise from the text report
               ... until clean or out of renders ─▶ vision critic (frames, no code) ─▶ one more round
```

Each role is a Claude API call (`claude-opus-5-6`, adaptive thinking, streaming, prompt caching,
server-side refusal fallbacks). The scene author works in text only: it reads render_check's report
(render errors with tracebacks, layout defects with the line that caused each), which
`evals/reports/2026-12-26-text-arm-v2` found enough to fix layout. The critic looks at the pixels, for
what geometry cannot show: wrong content, misleading labels, missing beats, drawing artefacts.

Every scene ends by holding the picture its plan's `hands_off` describes; none fades out. The
assembler joins the scenes with a half-second crossfade (`crossfade_s`). Into a scene that starts
empty, that reads as a fade to black; into one that redraws the same picture, it cannot be seen.

## Setup

ManimCE 0.19 with LaTeX and ffmpeg (see `evals/requirements.txt`), then:

```bash
pip install -r pipeline/requirements.txt
```

Credentials: `ant auth login`, or set `ANTHROPIC_API_KEY`. ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart

## Use

```bash
python -m pipeline make "Why does the determinant measure area?" --out jobs/determinant
```

```bash
python -m pipeline batch evals/reports/2026-12-26-e2e-pipeline/prompts.yaml --out jobs/e2e --set audit_final=true
```

`--set` changes any `PipelineConfig` field (`max_renders=3`, `critic_rounds=0`, `quality=medium`,
`max_cost_usd=10`) or role field (`scene_effort=medium`, `critic_model=claude-sonnet-5-6`). A job
directory holds everything the job made (see `pipeline/run.py`); running the same command again
reuses its storyboard and finished scenes. `python -m pipeline render` and `python -m pipeline
lookup` run the author's two tools by hand.

## Safety

Scene code is model-written and untrusted. It runs in a child process with a timeout, its own
working directory and an environment stripped of credentials, but that is not a sandbox: in
production, run jobs in a container with no network access and CPU, memory and disk limits.
Spend is capped per job (`max_cost_usd`, an estimate from list prices).

## Tests

```bash
python -m pytest pipeline/tests
```

No API calls: `pipeline/tests/fakes.py` (test-only) replays scripted model responses, while
renders, frame selection and assembly run for real.
