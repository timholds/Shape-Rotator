# Deviation: stand-in agents answer the model calls

Written and committed before any generation, as an addendum to PLAN.md. Everything in PLAN.md
holds except what is listed here.

## Why

PLAN.md assumed the Claude API could be reached. It cannot be reached from this cloud session: no
API key is available here, and none can be stored for api.anthropic.com in a cloud environment.
Tim chose to run the six prompts here with stand-in agents instead.

## What runs

The pipeline runs unchanged: `pipeline/` at 9f558b1 and `render_check.py` at 5047179, with
PLAN.md's configuration (the defaults plus `audit_final=true`). That covers:
- `make_video`;
- the storyboard checks and retry;
- the scene threads, three at a time;
- the render tool, budgets, nudge and turn limit;
- frame selection;
- the critic request and its notes to the author;
- the audit;
- assembly;
- every file a job writes.

The only thing replaced is the Anthropic client. `standin/bridge.py` passes the pipeline a client
whose every request is written to a channel folder. Its reply is read back as the assistant
message.

- **Planner and reviewers.** A stand-in reads the request: the system prompt, the schema and the
  user message. A reviewer also gets the same PNG frames the API would get, each after its label.
  It replies with one JSON object.
- **Scene authors.** A stand-in reads the system prompt, the tool definitions and each message
  the pipeline sends: the brief, tool results, the nudge, the critic's notes. It acts only
  through `tool render FILE`, `tool lookup NAME` and `tool done FILE`. These become the tool calls
  and end of turn the model would make. Each command prints exactly the tool result the pipeline
  built.
- **Stand-ins** are general-purpose subagents, each starting from an empty context. The messages
  the orchestrator (Claude, in this session) sends them are fixed in `standin/PROMPTS.md`. One
  author keeps its context across the critic round, as the API conversation does. Every critic
  call, the audit included, gets a fresh stand-in.
- **Jobs** run in their own processes, three at a time. The first three are `bayes_medical_test`,
  `determinant_area` and `fourier_square_wave`; the other three follow. `python -m pipeline batch`
  would run them one after another with the same configuration. Each job is run with
  `python evals/runs/2026-12-26-e2e-pipeline/standin/bridge.py run <id>`.

The bridge was checked with a scripted stand-in on a throwaway job. That check covered the planner
retry, an author's lookup, render and end of turn, a critic round that sends notes back, a
revision, the audit, schema rejection and the job files.

## How this differs from the API run, and what that means

1. **A different model.** The stand-ins run on this session's subagent model, with its own
   reasoning, not on `claude-opus-5-6` with adaptive thinking at effort high. The results measure
   the pipeline with a capable model of the same family, not with the configured one.
2. **A different harness.** Each stand-in has its own agent system prompt and general tools
   (read, write, shell). The pipeline's prompt reaches it as a file. Rules confine it:
   - it runs only its `tool` or `answer` command;
   - it reads only its own channel folder;
   - it never runs Python or manim, never opens renders or frames other than those it is sent,
     never opens the repository (including `prompts.yaml` with its rubrics), and never uses the web.

   I audit every stand-in's tool calls from its transcript and report every breach, with its scene.
3. **Structured output.** The API constrains decoding to the schema. Here `answer` refuses JSON
   that does not validate and shows the error, and the stand-in sends again. The storyboard's
   limits are not checked by `answer`, so the pipeline's own retry still runs.
4. **Not tested here: the API code path in `llm.py`.** That covers:
   - building the request;
   - streaming;
   - prompt caching;
   - server-side refusal fallbacks;
   - schema enforcement;
   - resends;
   - the spend cap.

   Unit tests are all that cover it.
5. **Cost and wall time.**
   - **Cost:** the pipeline logs every call with zero tokens, under the model name `standin`.
     Cost is not measured. As a rough proxy, I record each stand-in's total tokens from its
     completion notice. That figure cannot be compared with API cost, because it includes the
     stand-in's own harness.
   - **Wall time** includes stand-in latency, and three jobs share 4 CPUs.
   - The cost and wall-time predictions are therefore not tested. The other predictions stand
     unchanged.
6. **The relay.**
   - I start a stand-in when the bridge asks for one and forward each new message. I edit no
     message or reply.
   - If a stand-in stops without replying, it gets one fixed reminder. If it still doesn't reply,
     the call is failed with an error reply, as an API outage would fail it, and that is reported.
   - No job, scene or call is rerun to get a better result.
