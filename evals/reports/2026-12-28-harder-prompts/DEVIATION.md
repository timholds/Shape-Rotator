# Deviation: the run stopped part way and was resumed

PLAN.md runs six jobs straight through with stand-ins. This one stopped part way, and was resumed
about 40 hours later, at 22:35 UTC on 2026-12-29. Nothing in the pipeline changed; the stand-in
harness gained a way to restart a job.

## What happened

At about 06:00 UTC on 2026-12-28 the stand-ins hit a usage limit. Six of them stopped mid-call: the
authors of gradient Part4, backprop Part3 and Part4, and wagon Part2 and Part3 (the last two while
revising), and the reviewer of wagon Part1 (whose answer had already been sent). The request for
wagon Part4's author, made at 05:59:20, was never answered. By the next session the job processes
were gone, with no DONE or CRASH line in `jobs/events.log`.

At that point svd_unit_circle and pendulum_amplitude had finished (both ok); gradient_steepest_3d,
backprop_numbers and wagon_wheel_aliasing had stopped part way; pagerank_small_web had not started.
Commit 127e499 is a snapshot of everything up to then.

## How the three jobs were resumed

1. **The pipeline's own resume.** `make_video` run again in the same directory keeps the storyboard
   and every scene whose outcome is ok, and starts the other scenes over. So no planner call was made
   again, and the finished scenes (gradient 1-3, backprop 1-2, wagon 1) were not touched.
2. **Replay of what the stand-ins had already answered.** A restarted scene makes its requests again,
   in the same order. `standin/bridge.py` now answers a request that was sent before the restart
   from the recorded reply (`outbox/NN.json`), after checking that the request is the one recorded
   (`inbox/NN.md`): the text must match except for render wall times, and each image must match to
   within the critic's own threshold for a visible change (`CHANGED_PIXEL_DELTA`, 16 levels of 255).
   A mismatch holds the job (REPLAY-MISMATCH in the log). Each replay is logged as a REPLAY line, with
   the largest pixel difference when there is one.
3. **The same code.** By the restart this checkout had moved on (7c3116f and e99d57a, the two fixes
   this run turned up). The restarted jobs ran the pipeline from a checkout of d979050, the commit
   PLAN.md names, through `STANDIN_CODE`; each job's CODE line in the log records it. Had they run the
   fixed critic, replay would have failed: the fix changes the frames a critique is sent.
4. **The stand-ins that had stopped** were resumed with one of two messages, both new:
   - cut off while a tool call ran: "Your session was cut off while your last tool call was running.
     Its result is now in DIR/inbox/NN.md. Read it there (do not repeat that call) and carry on as
     before, with the same rules."
   - cut off while answering a message: "Your session was cut off while you were answering
     DIR/inbox/NN.md. That message is still waiting for you: carry on from where you stopped, with the
     same rules."

   Requests nobody had begun (wagon Part4's author) went to new stand-ins with the usual template.

## What this changes

- **Renders of the restarted scenes were made twice**, from the same scene files with the same code.
  The second render is the one on disk. They match the first except for wall times and video
  encoding: one critic frame, taken from the video, differed in 161 pixels by at most 11 levels.
- **The first wagon restart was stopped and run again.** Its replay check compared images exactly,
  and held the job on that frame. No stand-in had been given anything from it; the check was relaxed
  to the critic's threshold and the job restarted (22:38:43).
- **The call log is in two parts** for the three resumed jobs: `calls.before-restart.jsonl` (all calls
  up to the stop) and `calls.jsonl` (every call after it, replayed ones included, and for wagon those
  of the stopped first restart too). So the logs count some requests two or three times. The count
  of requests each role made is taken from the bridge instead: one `inbox/NN.md` per request, each
  answered once. Likewise `JOB.before-restart.out` and `JOB.out` (wagon's: the second restart only).
- **Five stand-ins saw one extra message**, quoted above, that an uninterrupted run would not have
  sent: the authors of gradient Part4, backprop Part3 and Part4 (cut off in a tool call) and wagon
  Part2 and Part3 (cut off while answering). Each carries on the same conversation, so what it knows
  is unchanged. The wagon Part1 reviewer had already sent its answer and was not needed again.
