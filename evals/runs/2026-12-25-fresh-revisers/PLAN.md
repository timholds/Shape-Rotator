# Fresh-reviser replication of the revision experiment (pre-registered)

Written and committed before any reviser was started.

## Why

In `../2026-12-21-revision` one session revised every scene, and it had already seen the baseline
videos and listed their defects. To limit that, it was held to a discipline: edits had to cite
evidence their arm was given, and B was nested in A. This run removes the contamination instead
of working around it, and asks whether that run's result still holds:

- the text report fixed 8 of 8 flagged defects and 0 of 10 unflagged ones;
- the report plus the contact sheet also fixed 7 of the 8 unflagged defects visible in the sheet,
  one more partially.

## Design

- **Revisers:** 10 subagents, one per prompt × arm, each starting from an empty context. Each gets
  one folder, `<prompt>/<arm>/`, and its prompt text, committed as `prompt.txt`.
  - Both arms get the baseline `scene.py` and the checker's `feedback.txt`.
  - `report_sheet` also gets `contact_sheet.png`.
  - The two arms' prompts differ only in those lines.
- **Independent arms.** Each arm revises the baseline on its own; B is not built on A. A reviser
  may fix anything it can infer from the code, not only what its evidence names. This measures
  what a model does with each kind of feedback, not what a disciplined one is allowed to do.
- **Isolation:**
  - no rendering, and no code that imports manim;
  - nothing to be opened outside the folder, apart from manim's installed source for API checks;
  - each reviser writes `edits.md` (each edit and its evidence) and `audit.md` (every file it
    opened and every command it ran), and replies only `done`.
  An audit listing anything else is reported, and that cell is flagged.
- **Rendering:** `render_check` at 480p15. A render error goes back to the same reviser as its
  traceback alone, at most 3 attempts. Layout problems are results, not things to fix.

## Grading, blind to arm

- A seeded script shuffles each prompt's two revisions into labels `P`/`Q` and writes the key to
  disk. It builds the grading images under those labels, from the baseline video and the two
  revisions:
  - frames wherever a revision differs from the baseline;
  - the full 1 fps film strip of each revision.
- Claude grades from those images. It reads no `edits.md`, `audit.md`, scene diff or key until
  its grades, by label, are committed (`grades_blind.yaml`).
- The grading follows `../2026-12-21-revision`: each of the 10 known baseline defects is fixed,
  partial or remaining, every new defect is a regression, and the rubric is graded per
  `evals/benchmark.yaml`.
- Flagged defects come from `render_check`, as before.

## Predictions

| | previous run (same session, nested) | prediction here |
|---|---|---|
| A: flagged defects fixed | 8 / 8 | ≥ 7 / 8 |
| A: unflagged fixed (of 10) | 0 | 0–3. Code reading can reveal draw-order and grid-size problems, but not most of the others. |
| B: flagged defects fixed | 8 / 8 | ≥ 7 / 8 |
| B: sheet-visible unflagged fixed (of 8) | 7 + 1 partial | ≥ 5 |
| mid-animation defects fixed (of 2), either arm | 0 | 0–1 |
| regressions, across the 5 A revisions | 1 | ≥ 1 |

## How to read the result

- **A fixes clearly more unflagged defects than 0:** the previous run understated the text arm,
  because its discipline kept it from acting on what the code shows.
- **B fixes clearly fewer than 7:** the previous run's sheet arm was inflated by a reviser that
  already knew the defects.
- **Both close to the previous run:** the result replicates.

With n = 1 per cell, a difference of a defect or two per arm is noise. Each prompt contributes
both arms, so compare them within prompt.
