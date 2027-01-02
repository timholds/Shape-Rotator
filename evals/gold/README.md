# Hand-scored set for calibrating the vision judge

29 short videos, scored blind by Tim, to compare with `verify.py --judge`. **If you are scoring, do not open
`key.json` or `scenes/` until you are done: they say what is wrong with each video.**

- `items.json`: what the scorer and the judge both see: an opaque id, the question and the rubric. An item that is
  one part of a longer video usually carries only the rubric items that part is about.
- `scenes/<id>.py`: the scene. Render it with `python evals/render_check.py evals/gold/scenes/v01.py --out DIR`.
  Use `verify.render`, not `verify.verify`: the code check refuses some of these scenes.
- `key.json`: category, source, known faults, whether a fault was planted, and the results of the free checks.
  The category is our guess at why the item is here, not a label to grade the judge against. Tim's scores are.

| category | items | what it tests |
|---|---|---|
| good | 7 | false alarms |
| incomplete | 5 | polished, but misses rubric items |
| bad_layout | 6 | whether unreadable content is credited (2 planted) |
| wrong_math | 7 | missed errors (4 planted in polished scenes, so that wrong does not always mean ugly) |
| trivial | 4 | credit for captions alone |

Scores are per rubric item (yes, no, can't tell), plus false statements, layout and an overall keep or drop. The judge
returns only the first two. The free layout check and the verdict can be compared with the others.
The order is shuffled in three mixed blocks (1-10, 11-20, 21-29), so a partial pass is usable.

Limits: 8 of the 29 answer the Cholesky prompt, and with 7 items holding visible false math an estimate of how many
errors the judge misses will be rough.
