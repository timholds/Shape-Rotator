# Blind grading

Each folder holds one prompt's videos, labelled X, Y, Z in an order shuffled per prompt.
They differ only in layout fixes, so watch for what you would notice as a viewer.

1. Watch each video. In `grades.yaml`, give each rubric item `met`, `partial` or `missed`, and a
   `layout` score from 1 (defects that get in the way) to 5 (nothing to fix).
2. Rank the videos of each prompt, best first.
3. Only then open `key.json`. Its hash is in the run's report, so it cannot have changed.

The prompts and rubrics are in `evals/benchmark.yaml`.
