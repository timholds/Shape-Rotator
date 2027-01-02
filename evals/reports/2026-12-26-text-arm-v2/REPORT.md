# Text-only revisers with checker v2's report: they match the sheet arm

Plan: [PLAN.md](PLAN.md), committed (b2e8d5d) before any reviser started.

**Question.** In [the replication](../2026-12-25-fresh-revisers/REPORT.md), a fresh text-only
reviser with render_check v1's report fixed 9 of the baseline's 15 unflagged defects. With the
contact sheet as well, a reviser fixed 13. render_check v2 now names 13 of the 15 in text
([validation](../2026-12-26-checker-v2/REPORT.md)). Given v2's report and no image, does a fresh
text-only reviser fix as much as the sheet arm did?

**Answer.** On these scenes, yes. Five fresh revisers (A″), one per prompt, fixed:

- **13 of the 15** baseline defects: every one that v2 names, and neither of the two it cannot see;
- **all 8** defects that v1 flags.

They made no regressions that I found. All five renders worked on the first attempt, and v2 finds
nothing in any of them. B′, the sheet arm, also fixed 13, but not the same 13. Each arm missed
something the other caught:

- **B′** fixed the gap in the p = 40 square, which is visible in the sheet. It missed the grid line
  through `v₂`, which is hard to see at contact-sheet size.
- **A″** fixed the `v₂` line, which v2 names. It missed the gap, which v2 cannot see.

| | A′: v1 report | B′: v1 report + sheet | **A″: v2 report** |
|---|---|---|---|
| v1-flagged defects fixed, of 8 | 8 | 8 | **8** |
| v2-named defects fixed, of 13 | 9 | 12 | **13** |
| vision-only (D9, D10) fixed, of 2 | 0 | 1 | **0** |
| all baseline defects fixed, of 15 | 9 | 13 | **13** |
| regressions | 0 | 0 | **0** |
| v2 findings left (same checker) | 5 | 2 | **0** |
| render attempts | 1 each | 1 each | **1 each** |
| lines changed per scene (+/−) | +13…55 / −6…26 | +10…49 / −5…21 | **+11…43 / −6…17** |
| layout, mean of 5 (1–5) | 4.0 (blind) | 4.6 (blind) | 4.4 (not blind) |

The A′ and B′ counts include the 2026-12-26 errata. Every A″ call is in [run.yaml](run.yaml), with
its crop in `evidence/`.

## Predictions

| | prediction | outcome | |
|---|---|---|---|
| v1-flagged fixed, of 8 | 8 | 8 | held |
| v2-named fixed, of 13 | 11–13 | 13 | held (top of the range) |
| D9, D10 fixed | 0 | 0 | held |
| all fixed, of 15 | 11–13 | 13 | held |
| regressions | 0–2 | 0 | held |
| rubric items lost | 0 | 0 | held |
| v2 findings left | ≤ B′'s 2 | 0 | held |
| expected misses: N2 (`v₂` line), D2 (`λ_min`) | missed | both fixed | **wrong** |

**Why the expected misses were wrong.** I expected N2 to be missed because its finding names only
"a `Line` made at construct:89", in a loop that makes many lines. The reviser did not need to know
which line it was. It backed both labels, the same move every other text in the scene uses.

The `λ_min` finding is 0.11 units long, but it gives the point "around x=0.5, y=0.2". The
reviser worked out that the arrow tip sits inside the outer contour, and moved the label past the
contour's right edge.

Under the plan's reading rules, ≥ 12 of 15 with ≤ 1 regression means text that names the defect
is as good as the sheet on these scenes.

## Findings

1. **Naming the defect is what mattered, not seeing it.** v1's text report named none of the 15,
   and A′ fixed 9 of them by reading the code. v2's report names 13, and A″ fixed all 13. The sheet
   arm saw them in pictures and fixed 12 of those 13, plus one that only a picture shows.

   Each feedback type finds what it can represent and nothing else:
   - D9, the name lagging the morph, is semantic. No arm fixed it.
   - D10, the gap in the p = 40 square, is purely visual. Only the arm with the image fixed it.

2. **The text arm fixed a defect the image arm missed.** N2, the grid line through `v₂`, is 0.18
   units of a faint line at 480p. It was missed by both revision arms and by every grading until
   v2. A crossing that small is unreliable to see at contact-sheet size, and reliable to measure.

3. **Revisers fix what the report points at, and more.** Some edits fixed problems no finding
   named, found by reading the code. In diagonalizable, three draw-order fixes put the
   parallelogram, the eigen-grid and the eigenline below the arrows. In mse, "nearly a square" was
   moved off the unit-ball grid's edge line. That faint crossing is in the baseline but not among
   the 15, because v2 lets a NumberPlane run under text. None of these broke anything.

4. **The one-pass rule made one reviser rebuild the checker.** The hilbert reviser took 31 minutes;
   the other four took 6–11. It wrote a numpy model of the scene's layout and checked it against
   the report's numbers: 1.21 units of overflow against the reported 1.23. Then it searched for
   placements in that model.

   The rules forbade rendering, so it rebuilt render_check by hand. In a real scene agent, render
   and check are a tool call that takes about 30 s. The same reviser with that tool in a loop
   would be faster, and it would check its own edits against the real geometry.

## For the architecture

- **The scene agent's loop is render → render_check v2 → revise, in text.** On these scenes it does
  everything the contact sheet did except one visual defect, plus one the sheet missed. It costs
  17–34 s of rendering per iteration at 480p, and no image tokens. Give the agent render_check as a
  tool instead of a single pass. Cap the iterations; three is a reasonable start.
- **Keep one vision pass, after the loop converges.** It is for what geometry cannot see: wrong
  names and labels (D9), drawing artefacts (D10), and contested calls such as a ball passing
  behind a title band. Give it each beat's intent. Both of D9 and D10 are about whether the
  picture means the right thing, not where things are.
- **Stop measuring on these five scenes.** They have now been used to design checker v2, to
  validate it and to test it in a loop. 13 of 13 here is an upper bound. The next numbers worth
  having come from new prompts, through the whole pipeline: planner → scene agents with
  render_check → vision critic → assembler.

## Limitations

- **Not blind.** There is one new arm, so I knew which version I was grading. I called each defect
  from crops at its own time and place, and the crops are committed. The layout scores are mine
  and are not comparable to A′ and B′'s blind ones. The defect counts are the main result.
- **The checker was built on these defects.** v2's checks were designed from these 15 defects'
  descriptions, so a report that names them all is the best case. On new scenes, v2 will miss
  defects of kinds it was not designed for, and the text arm will miss them too.
- **The regression search was sampled.** I looked at every changed stretch of each video at 1 fps
  or finer, and v2 finds nothing on any revision. A brief mid-animation defect between samples, of
  a kind v2 does not check, could be missed.
- **n = 1 per prompt, 5 prompts, one model.** A difference of one defect is noise. A″ and B′ tie
  13–13, so the claim is "as good as", not "better".
- **The rules differ slightly from A′'s.** The prompt describes v2's checks instead of v1's, and
  each reviser has a private `work/` directory. Neither change gives the reviser information about
  the scene.

## Isolation

I checked each reviser's tool calls in its subagent transcript, not only its own `audit.md`. Each
one:

- read only its own folder and manim's installed source;
- ran only `py_compile`, file listing, `diff`/`cmp`/`cp` inside its folder, and numpy (and, in mse,
  scipy) scripts it wrote in `work/`;
- rendered nothing and imported no manim.

The `scene_orig.py` copies in `work/` are backups and were never run. `__pycache__` directories,
from `py_compile` or from my renders, are git-ignored.

## Reproduce

```bash
cd evals/runs
# each reviser: a fresh agent told to read <prompt>/report_v2/prompt.txt and follow it
sh -c 'P=2026-12-26-text-arm-v2/<prompt>/report_v2; mkdir -p $P/render && \
  python ../render_check.py $P/scene.py --out $P/render > $P/render.log 2>&1'
python ../compare_strip.py 2026-12-21-revision/<prompt>/baseline/render/<Scene>/<Scene>.mp4 \
  2026-12-26-text-arm-v2/<prompt>/report_v2/render/<Scene>/<Scene>.mp4 --labels A2v2 --out /tmp/cmp
```
