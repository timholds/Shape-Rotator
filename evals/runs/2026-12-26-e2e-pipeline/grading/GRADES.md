# Grades

Graded by the orchestrator, not blind, from the final renders' keyframe sheets (`grading/<job>/keys_*.jpg`) and the
scene code, following PLAN.md. A rubric item scores 1 if the video does it and the numbers on screen are right, ½ if it
is shown but incompletely or with a slip, 0 otherwise. Content errors are things on screen that are false. Layout is
1 (unwatchable) to 5 (nothing to fix).

The end-of-scene fade to black is graded neither as a content error nor as a layout fault: scene.md tells authors to
fade out unless `hands_off` says the next scene continues the picture (see REPORT.md, "The fade conflict").

## fourier_square_wave: rubric 5/5, bonus yes, content errors 0, layout 4

| Item | Score | Evidence |
|---|---|---|
| R1 square wave and (4/π) sin x | 1 | Part1 #3 to #9: dashed target, then S₁(x) = (4/π) sin x |
| R2 odd harmonics, 4/(πn) | 1 | Part1: S₂ to S₄ written out; Part1 #29 Sₙ = (4/π) Σ sin((2j−1)x)/(2j−1) |
| R3 ≥ 3 partial sums approaching | 1 | Part1 #16 to #32: n = 2, 3, 4, 6, 10, 25 |
| R4 flattens the top, steepens the jump | 1 | Part1 #19 "It trims the hump and steepens the climb"; Part2 zoom: each term adds slope 4/π at 0 (true: d/dx (4/π) sin(kx)/k = 4/π at 0) |
| R5 curves match the formula | 1 | Code: `C * np.sum(np.sin(ks*x)/ks)` over odd k. Peak readouts 1.20 (n = 2), 1.19 (n = 3), 1.18 (n = 5, 10, 50) against the reference 1.200, 1.188, 1.180, limit 1.179 |
| Bonus: Gibbs | yes | Part3: "The bump beside the jump stays about 1.18 tall", "it narrows but never shrinks", and a point at x = 0.3 that the bump slides past |

Layout: clean throughout. The tick labels and the `n = …` counter are small at 480p. 4.

## determinant_area: rubric 5/5, bonus no, content errors 0, layout 4

| Item | Score | Evidence |
|---|---|---|
| R1 matrix takes the unit square to the columns' parallelogram | 1 | Part1: A = [[3, 0], [0, 2]], î and ĵ to the columns, the square to a 3 by 2 rectangle; Part2: [[3, 1], [1, 2]] |
| R2 area = \|ad − bc\|, numbers right | 1 | Part1 3·2 − 0·0 = 6; Part2 3·2 − 1·1 = 5, and the box-minus-pieces derivation (a+b)(c+d) − ac − bd − 2bc = ad − bc, which is right |
| R3 every area scales by the same factor | 1 | Part3: 16 small squares each become tiles of 5/16; a disc of area π(0.5)² ≈ 0.785 becomes an ellipse of 5 × 0.785 ≈ 3.93 |
| R4 negative det flips orientation | 1 | Part4: M = [[2, 1], [0, t]], t = −1, det = −2; the white arrow from green to red turns the other way |
| R5 zero det collapses | 1 | Part4: t = 0, "the square is squashed onto a line" |
| Bonus: det = 0 ⇔ no inverse | no | not mentioned (no "inverse" in any scene) |

Not errors, but loose: Part2's title "A tilted square" names a parallelogram; Part3 closes on "det A = the factor by
which A scales every area" without the absolute value (Part4 then states |det A| correctly). Layout: the captions
and the panel fractions are small (the critic flagged the fractions in Part3); no collisions. 4.

## bayes_medical_test: rubric 5/5, bonus yes, content errors 0, layout 4

The planner chose 10,000 people, so the reference counts scale by 10: 100 sick, 90 true positives, 891 false
positives, 90/981 = 9.17%.

| Item | Score | Evidence |
|---|---|---|
| R1 concrete population split by prevalence | 1 | Part1: 10,000 people into 100 sick and 9,900 healthy |
| R2 TP = 90% of sick, FP = 9% of healthy, counts right | 1 | Part1: 90 positive, 10 negative; 891 positive, 9,009 negative |
| R3 P(D \| +) ≈ 9% as a ratio of positives | 1 | Part2: 90 / (90 + 891) = 90/981 ≈ 9.2%; "Roughly 1 in 11" (981/90 = 10.9) |
| R4 why it is low | 1 | Part3: area picture, "90% of a thin sliver vs 9% of nearly everyone"; the false alarms restacked to the same height are 9.9 times as wide (891/90 = 9.9, right) |
| R5 tied to Bayes' rule | 1 | Part4: the formula, then 0.9 × 0.01 / (0.9 × 0.01 + 0.09 × 0.99) = 0.009/0.0981 ≈ 9.2% |
| Bonus: prevalence | yes | Part4: P(D \| +) against P(D): 1% gives ≈ 9%, 10% gives ≈ 53% (true: 0.09/0.171 = 0.526), 50% gives ≈ 91% |

Layout: Part1's "9,009 negative" box touches "891 positive" (the critic caught it as minor; the checker did not). Part4's
two-line caption is crowded under the formula. Otherwise clean. 4.

## dice_bell_curve: rubric 5/5, bonus yes, content errors 0, layout 4

| Item | Score | Evidence |
|---|---|---|
| R1 one die uniform, 1/6 each | 1 | Part1 #5 to #21: faces rolled into six equal bars at 1/6 |
| R2 two dice exact, 7 most likely at 6/36 | 1 | Part1: the 6 × 6 table of sums ("36 equally likely pairs"), grouped into the triangle; "Sum 7: 6 ways. Sums 2 and 12: 1 way each." The fraction 6/36 is not written, but the counts out of 36 are |
| R3 n ≥ 5 bell-shaped with exact probabilities | 1 | Part2: 3 dice, 27 ways at 10 and 11 (27/216 = 0.125). Part3: 5 and 10 dice; "Sum 35: 4,395,456 ways" out of "60,466,176 equally likely rolls" (both exact: 0.0727) |
| R4 why: more ways to make middle sums | 1 | Part1 groups the pairs by sum; Part2 builds the 3-dice counts as six shifted copies of the 2-dice triangle (a convolution): "Middle sums collect from all six copies. Edge sums, from one." |
| R5 CLT or normal overlay with 3.5n, 35n/12 | 1 | Part3: the overlay uses `mu = 3.5 * n`, `sd = sqrt(n * 35 / 12)`; "the bell curve, or normal distribution"; Part4 names the Central Limit Theorem |
| Bonus: the start shape does not matter | yes | Part4: a lopsided die (faces 1, 1, 1, 2, 2, 3), 20 of them, with a normal of mean 100/3 and sd 10/3 (both right: the die has mean 5/3, variance 5/9) |

Layout: clean. The 1/6 tick label is small and the Part1 baseline runs into "face" (both flagged minor by the critic).
Part2's counter reads "2 dice" while the third die's copies are being stacked, which is defensible (it labels the
distribution being shifted). 4.

## momentum_narrow_valley: rubric 5/5, bonus yes, content errors 0, layout 4

Recomputed from the scenes' own constants: f = x²/50 + y²/2 (curvatures 1/25 and 1, κ = 25), start (−5, 1), η = 1.9,
β = 0.5, heavy-ball v ← βv − η∇f, θ ← θ + v. Plain GD after 20 steps is at (−1.029, 0.122), distance 1.04; momentum
after 20 steps is at distance 0.091; plain GD first gets that close at step 51. η = 2.1 gives y factors −1.1ᵏ, which
leave the valley. Every readout on screen (5.10, 4.71, 3.70, 3.42, 2.95, 2.45, 1.04, 0.09, "51 steps") is right; the
scene code asserts them against the same arrays.

| Item | Score | Evidence |
|---|---|---|
| R1 elongated quadratic contours | 1 | Part1: f(x, y) = x²/50 + y²/2, five nested ellipses |
| R2 GD zig-zags, steps from the gradient | 1 | Part1: −η∇f at the start split into along 0.38 and across 1.9 (right: −1.9 × (−5/25, 1)); 20 steps of the zig-zag |
| R3 momentum builds speed along, oscillation cancels | 1 | Part2: velocity as a running sum, 1 + ½ + ¼ + … = 2 along the floor and 1 − ½ + ¼ − … = 2/3 across; Part3: the race |
| R4 both update rules right | 1 | Part1 θₖ₊₁ = θₖ − η∇f(θₖ); Part2 vₖ₊₁ = βvₖ − η∇f(θₖ), θₖ₊₁ = θₖ + vₖ₊₁ |
| R5 same number of steps, momentum closer, true | 1 | Part3: at step 20, GD 1.04 against momentum 0.09; "Plain GD needs 51 steps to get as close" |
| Bonus: condition number | yes | Part4: κ = curvature across / curvature along = 25, then 100; steps ∝ κ against ∝ √κ for tuned momentum |

Loose, not counted as an error: Part4's bars are schematic (heights 0.03κ and 0.03√κ, no axis), so at κ = 25 they show
momentum needing a fifth of the steps, while the race the viewer just watched, at an untuned β = 0.5, showed 20
against 51. The labels say "∝" and "tuned", so nothing on screen is false, but the picture overstates the race.
Part2's effective-step formulas η/(1 − β) = 3.8 and η/(1 + β) = 1.27 are right.

Layout: Part1's final render keeps one checker finding the author judged harmless (a label's background box covers a
contour tip for about 5 s). Tex captions came out smaller than Text captions in three scenes (the critic flagged each).
4.

## softmax_temperature: rubric 5/5, bonus yes, content errors 0, layout 4

Recomputed from the scenes' own logits z = (2.0, 1.0, 0.5, −0.5) for mat, sofa, floor, moon: T = 1 gives
(0.598, 0.220, 0.133, 0.049); T = 0.5 (0.839, 0.114, 0.042, 0.006); T = 2 (0.423, 0.256, 0.200, 0.121); T = 0.1
(1.000, 0.000, 0.000, 0.000); T = 10 (0.282, 0.255, 0.243, 0.220). Every value on screen rounds from these. The five
draws u = (0.15, 0.55, 0.72, 0.90, 0.35) give "mat mat mat sofa mat" at T = 0.5 and "mat sofa floor moon mat" at
T = 2, as shown.

| Item | Score | Evidence |
|---|---|---|
| R1 the formula with T | 1 | Part2: pᵢ = e^(zᵢ/T) / Σⱼ e^(zⱼ/T), with the scaled scores zᵢ/T shown under the bars |
| R2 fixed logits, T = 1 right | 1 | Part1: 0.60, 0.22, 0.13, 0.05, and the worked p_mat = 7.39/12.36 ≈ 0.60 |
| R3 low T sharpens, high T flattens, two more T right | 1 | Part2: T = 0.5 and T = 2; Part3: the dial to T = 0.1 and T = 10 |
| R4 order never changes | 1 | Part3: "The order never changes. T only sets how peaked it is." |
| R5 sampling | 1 | Part1: drop a random point on the probability strip; Part4: the same five draws at T = 0.5 and T = 2 |
| Bonus: limits | yes | Part3: "Near T = 0, the model always picks the top word" (one-hot at T = 0.1) and "all four words head toward 0.25 each" with a 0.25 guide line |

Layout: the worked example's exponents are tiny (the critic flagged them) and Part4's two word lists differ in size by
about 10%. Otherwise clean. 4.

## Summary

| Job | Rubric (of 5) | Bonus | Content errors | Layout |
|---|---|---|---|---|
| bayes_medical_test | 5 | yes | 0 | 4 |
| determinant_area | 5 | no | 0 | 4 |
| fourier_square_wave | 5 | yes | 0 | 4 |
| momentum_narrow_valley | 5 | yes | 0 | 4 |
| dice_bell_curve | 5 | yes | 0 | 4 |
| softmax_temperature | 5 | yes | 0 | 4 |
| **Total** | **30 / 30** | 5 of 6 | **0** | median **4** |

## Critic validity, round 1 (blocker and major issues)

| Job | Scene | Issue | Real? | Fixed? |
|---|---|---|---|---|
| fourier | Part1 | ends black instead of the hand-off picture | yes, by the plan; caused by the fade conflict | yes (render 2 ends on the picture) |
| determinant | Part3 | the origin tile the plan says is indicated never is | yes: "each small square becomes a tile" has no referent | yes (render 2 highlights it, #7 and #8) |
| bayes | Part4 | ends black instead of the hand-off picture | yes, by the plan; caused by the fade conflict | yes (render 3 holds the curve) |
| momentum | Part3 | "momentum: 0.09 at step 20" runs into "distance to minimum" | yes | yes (render 2 splits it onto two lines) |
| momentum | Part4 | "plain GD" runs into "tuned momentum" | yes | yes (render 2 moves the bars apart) |

All five are real and all five were fixed; the audits of the five revised renders found no blocker or major issue.

Minor issues in round 1: 37 across the six jobs. The 16 in fourier, determinant and bayes were each checked against the
frame they cite, and none is false. The 21 in dice, momentum and softmax were checked against the sheets where the
sheets show them (small exponents and fractions, a label covering a dot, ragged label heights, the fade), and none was
found false, but not each one against its own frame. Minor issues do not start a revision, so most of them are still in
the final videos, bayes Part1's touching boxes among them.

The fade, from each render's last frame. A frame counts as empty when its brightest pixel is below 24 of 255, which
is the check the render tool now runs. 22 of the 24 first renders fade out at the end: 21 to an empty frame, and
momentum Part3 to the orange trail dots its fade-out missed. Only bayes Part1 and softmax Part3 end on their picture. (A first count, from mean brightness below 1, put
momentum Part3 among the empty frames.) The round-1 critic named the fade-out in 15 of the 22, inconsistently for one
and the same defect: major in 2 (fourier Part1, bayes Part4), minor in 13, and not at all in 7 (bayes Part2 and Part3,
dice Part3, fourier Part2 and Part3, momentum Part2, softmax Part1). It was removed in 4 scenes: the 2 rated major, plus
determinant Part3 and momentum Part4, whose authors dropped it while fixing another major issue. Of the 24 final
scenes, 17 end on an empty frame and momentum Part3 on its stray dots.

## Critic misses

None that change meaning. Let pass by the critics:
- determinant Part2's "tilted square" and Part3's missing absolute value (loose wording);
- momentum Part4's schematic bars, which overstate the race the viewer has just watched (see above);
- momentum Part3's last frame, which keeps the orange trail dots the fade-out missed. The round-1 critique called the
  frame empty, and the audit did not mention it.

## Checker misses

Three collisions the critic caught were not reported by render_check v2:
- momentum Part3 and Part4 (both major): two single-line Text labels side by side, overlapping horizontally. For Part4,
  "plain GD" spans x = 1.61 to 3.19 and "tuned momentum" x = 2.99 to 6.21, both 0.28 tall (font size 26). The overlap
  is 9.9% of the smaller box, just under `OVERLAP_FRACTION` = 0.10, so `text_overlap` stays silent. `text_gap` skips
  the pair because the facing edge they share is 0.28 long, under `MIN_SHARED_EDGE` = 0.30. Part3 is the same case:
  "distance to minimum" and "momentum: 0.09 at step 20" overlap by 0.12 units, 3.1% of the smaller box, along the same
  0.28 edge. (Boxes recomputed with `render_check._text_box` from the scene's own text, size and position.) At font size 26 or below,
  no single line of text is tall enough to share a 0.30 edge, so side-by-side collisions of short labels can only be
  caught by `text_overlap`.
  *Since fixed for boxes that intersect:* both are now reported (`../../2026-12-28-text-gap/REPORT.md`).
- bayes Part1 (minor): two boxes touching. Shape-on-shape contact is outside v2's checks by design.
